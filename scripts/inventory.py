#!/usr/bin/env python3
"""Read-only Git branch evidence. Never deletes, fetches, or merges."""
import argparse
import json
import os
import subprocess
import sys

ENV = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_NO_LAZY_FETCH": "1",
       "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0"}
for variable in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_NAMESPACE",
                 "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_INDEX_FILE"):
    ENV.pop(variable, None)


def inventory(repo, requested):
    def git(*args, allowed=(0,)):
        result = subprocess.run(
            ["git", "-C", repo, *args], stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV, timeout=45)
        if result.returncode not in allowed:
            raise ValueError(f"git {args[0]} failed ({result.returncode}): "
                             + result.stderr.decode("utf-8", "replace").strip())
        return result.returncode, result.stdout.decode("utf-8", "surrogateescape")

    def out(*args):
        return git(*args)[1].strip()

    if out("rev-parse", "--is-shallow-repository") != "false":
        raise ValueError("Shallow history cannot establish reliable ancestry.")
    if requested:
        base = requested
    else:
        code, value = git("symbolic-ref", "-q", "refs/remotes/origin/HEAD", allowed=(0, 1))
        if code != 0 or not value.strip().startswith("refs/remotes/origin/"):
            raise ValueError("No recorded origin default. Supply --base explicitly.")
        base = value.strip()
    commit = out("rev-parse", "--verify", "--end-of-options", base + "^{commit}")
    base_ref = out("rev-parse", "--symbolic-full-name", "--verify", "--end-of-options", base)

    worktrees = []
    for section in git("worktree", "list", "--porcelain", "-z")[1].split("\0\0"):
        fields = dict(item.partition(" ")[::2] for item in section.split("\0") if item)
        if fields:
            worktrees.append({
                "path": fields["worktree"], "head": fields.get("HEAD"),
                "ref": fields.get("branch"), "detached": "detached" in fields,
                "bare": "bare" in fields, "locked": fields.get("locked"),
                "prunable": fields.get("prunable"),
            })
    checked_out = {w["ref"] for w in worktrees if w["ref"]}
    anchored = {w["head"] for w in worktrees if w["head"] and w["detached"]}
    refs = []
    for row in git("for-each-ref", "--format=%(refname)%00%(objectname)%00%(symref)",
                   "refs/heads", "refs/remotes")[1].split("\n"):
        if not row:
            continue
        ref, tip, symbolic = row.split("\0")
        if symbolic:
            continue
        behind, ahead = map(int, out("rev-list", "--left-right", "--count",
                                    commit + "..." + tip).split())
        ancestor = git("merge-base", "--is-ancestor", tip, commit, allowed=(0, 1))[0] == 0
        if ancestor != (ahead == 0):
            raise ValueError("Graph results disagree; no trustworthy inventory.")
        reasons = []
        if ref == base_ref:
            reasons.append("integration-target")
        if ref in checked_out:
            reasons.append("checked-out")
        if tip in anchored:
            reasons.append("worktree-tip")
        refs.append({
            "ref": ref, "tip": tip, "ahead": ahead, "behind": behind,
            "ancestor_of_base": ancestor, "protection_reasons": reasons,
            "classification": ("protected" if reasons else
                               "integrated-by-ancestry" if ancestor else "needs-review"),
        })
    return {
        "schema": 1, "base": {"ref": base, "canonical_ref": base_ref or None, "tip": commit}, "worktrees": worktrees,
        "refs": refs, "limitations": [
            "Remote-tracking refs are cached; no remote, PR, or protection rules were queried.",
            "Ancestry alone is not cleanup authorization or proof of squash/rebase equivalence.",
            "Snapshot only; recheck exact tips, provider protections, and live work before action.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".")
    parser.add_argument("--base")
    args = parser.parse_args()
    try:
        data = inventory(args.repo, args.base)
    except (ValueError, OSError, subprocess.TimeoutExpired, KeyError) as exc:
        print(json.dumps({"schema": 1, "error": str(exc)}))
        return 1
    print(json.dumps(data, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
