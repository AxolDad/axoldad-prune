---
name: axoldad-prune
description: Audit Git branches without losing work. Use for branch pruning, stale branches, abandoned work, stacked PRs, worktree reconciliation, or cross-repo branch cleanup. Verify what reached the project, then recommend keeping, integrating, or archiving before any authorized deletion.
---

# AxolDad Prune

A branch name is disposable. Its work may not be. First find where the work belongs and preserve it. Only then consider removing the ref.

**Default: audit and recommend.** A review request does not authorize merging, uploading archives, deleting refs or worktrees, or changing repository settings. If execution is authorized, follow [the mutation and recovery runbook](references/recovery.md). Do not use the skill to justify an action outside the user's scope.

## Run the audit

1. **Establish the destination.** Resolve the actual repository, remote and default branch; confirm the intended target for release branches, forks, and stacked work. Use authoritative remote metadata when available. Record source, target and comparison SHAs. If access is missing or local refs disagree with the host, label the audit provisional. Work across more than one repo only within the requested scope; make separate decisions per repository.
2. **Find what may be in use.** Inventory local heads and remote heads, dirty and detached worktrees, relevant stashes, protected/default/release refs, open or stacked PRs, and known deployment, CI, or downstream references. Use the supported host API to verify open/merged PRs, branch protections, and current remote tip; never infer those from a tracking ref. If you cannot check a dependency or permission that matters, leave it as a hold. Local graph shortcut: from the installed skill, run `python scripts/inventory.py --repo <path> --base <ref>`. Without `--base` it requires a cached `origin/HEAD`. It never contacts the host, and its output is not deletion approval.
3. **Prove what landed.** Direct reachability of the exact tip from the current target proves its commits are in that history, not that desired behavior survived a later revert. Compare actual relevant file behavior when that matters. For squash, rebase, cherry-pick or rewritten bases, use [the integration evidence guide](references/integration.md). Closed PRs, age, names, approximate patch equivalence, and green CI alone are never proof. Identify residual work instead of rounding a partially integrated branch up to “merged.”
4. **Verify useful work.** Inspect the relevant diff and the project's current goal. Run its existing targeted tests on a clean, isolated worktree or clone only if needed and authorized; preserve dirty worktrees. If available and useful, pair with the project's engineering/review or Ponytail skill. Use UI, migration, security, or domain review only where the diff warrants it. Record the exact revision, checks run, gaps, and whether a failure also exists on the target. One green check is not evidence of integration. Include conflicts, dependencies, and any follow-up needed to safely land a usable slice.
5. **Return a short decision register.** Lead with valuable work at risk or blocked by another branch, not a list of ancient refs. For each relevant ref record repository, exact tip, target, protection/activity, integration evidence, residual work, validation, and one disposition:
   - **Keep:** active, protected, depended upon, or still uncertain.
   - **Integrate:** unique, useful work that needs a focused PR/cherry-pick; preserve its original until the destination is verified.
   - **Archive:** intentionally retired or deferred work, with a recoverable destination and an owner if known.
   - **Prune candidate:** exact work is verified integrated or explicitly retired, no live dependencies remain, and recovery is verified. Candidate does not mean pruned.

Before completing an authorized action, re-read the remote and local refs, protections, open PRs, deployment references, and worktrees. Stop if a tip, dependency, or proposed scope changed. Report the actual merged, archived, pruned, retained, and blocked counts separately. Never hide unique work just to make the branch count look better.
