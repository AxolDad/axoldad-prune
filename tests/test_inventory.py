import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "inventory.py"


class InventoryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="prune-test-")
        self.addCleanup(temp.cleanup)
        self.repo = pathlib.Path(temp.name) / "repository with spaces"
        self.repo.mkdir()
        self.git("init", "-b", "main")
        self.git("config", "user.email", "local@example.invalid")
        self.git("config", "user.name", "Local Fixture")
        self.git("config", "commit.gpgsign", "false")
        self.write("root", "base")
        self.git("add", "root")
        self.git("commit", "-m", "root")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args],
                                       stderr=subprocess.PIPE, text=True).strip()

    def write(self, filename, text):
        (self.repo / filename).write_text(text, encoding="utf-8")

    def run_inventory(self, *args, code=0):
        result = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(self.repo), *args],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def test_default_is_recorded_not_guessed(self):
        data = self.run_inventory(code=1)
        self.assertIn("--base", data["error"])
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        data = self.run_inventory()
        self.assertEqual(data["base"]["ref"], "refs/remotes/origin/main")
        self.assertNotIn("refs/remotes/origin/HEAD", [r["ref"] for r in data["refs"]])
        self.assertIn("cached", data["limitations"][0])

    def test_squash_unmerged_integrated_and_detached(self):
        self.git("branch", "merged/path")
        self.git("switch", "-c", "feature/branch+test")
        self.write("feature", "unique")
        self.git("add", "feature")
        self.git("commit", "-m", "feature one")
        self.git("switch", "main")
        self.git("merge", "--squash", "feature/branch+test")
        self.git("commit", "-m", "different squash commit")
        detached = self.repo.parent / "detached worktree"
        self.git("worktree", "add", "--detach", str(detached), "feature/branch+test")
        self.git("branch", "unmerged")
        self.git("switch", "unmerged")
        self.git("commit", "--allow-empty", "-m", "unique unmerged")
        self.git("switch", "main")
        self.git("branch", "alias-at-main")
        data = self.run_inventory("--base", "main")
        rows = {r["ref"]: r for r in data["refs"]}
        self.assertIn("checked-out", rows["refs/heads/main"]["protection_reasons"])
        self.assertIn("integration-target", rows["refs/heads/main"]["protection_reasons"])
        self.assertEqual(rows["refs/heads/alias-at-main"]["classification"], "integrated-by-ancestry")
        self.assertEqual(rows["refs/heads/merged/path"]["classification"], "integrated-by-ancestry")
        self.assertEqual(rows["refs/heads/unmerged"]["classification"], "needs-review")
        feature = rows["refs/heads/feature/branch+test"]
        self.assertFalse(feature["ancestor_of_base"])
        self.assertEqual(feature["ahead"], 1)
        self.assertIn("worktree-tip", feature["protection_reasons"])
        self.assertTrue(any(w["detached"] for w in data["worktrees"]))

    def test_invalid_base_returns_structured_error(self):
        self.assertIn("error", self.run_inventory("--base=--help", code=1))

    def test_audit_does_not_change_refs_or_dirty_checkout(self):
        self.git("branch", "alias")
        self.write("root", "locally changed")
        self.write("untracked", "keep private")
        head = self.git("rev-parse", "HEAD")
        before = self.git("show-ref"), self.git("status", "--porcelain=v1")
        data = self.run_inventory("--base", head)
        self.assertEqual(data["base"]["tip"], head)
        self.assertIsNone(data["base"]["canonical_ref"])
        self.assertEqual((self.git("show-ref"), self.git("status", "--porcelain=v1")), before)

    def test_full_bundle_restores_tip_in_empty_repo(self):
        tip = self.git("rev-parse", "HEAD")
        bundle = self.repo.parent / "archive.bundle"
        self.git("bundle", "create", str(bundle), "refs/heads/main")
        self.git("bundle", "verify", str(bundle))
        restored = self.repo.parent / "restore"
        restored.mkdir()
        subprocess.run(["git", "-C", str(restored), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(restored), "fetch", str(bundle),
                        "refs/heads/main:refs/heads/recovered"], check=True, capture_output=True)
        result = subprocess.check_output(["git", "-C", str(restored), "rev-parse",
                                          "refs/heads/recovered"], text=True).strip()
        self.assertEqual(result, tip)


if __name__ == "__main__":
    unittest.main()
