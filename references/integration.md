# Evidence that work reached the project

Use this when a branch is not an ancestor of its intended target, or when integration may have been reverted or only partially delivered.

| Evidence | What it establishes |
| --- | --- |
| Exact tip is an ancestor of the intended current target | The original commits are reachable. It does not establish that later commits kept the behavior. |
| Merged host PR and exact merge/squash SHA is reachable | The host records an integration event for a specific head and target. Check whether later branch commits and the requested behavior are covered. |
| Equivalent patches, range comparison, matching affected content | Evidence for review. Whitespace normalization, conflict resolution, splits, squashes, renames, binaries and reordered edits can obscure omissions or make a heuristic inconclusive. |
| Verified target behavior on the expected use case | Confirms the behavior tested, not the fate of every other change on the branch. |

## Preserve the residual, not just the feature name

- Record three snapshots: the reviewed source tip, the relevant comparison base, and the current integration target. For stacked work, identify each parent and retarget deliberately; avoid counting inherited work as unique.
- Compare both history and net content. `git log --left-right --cherry-pick <target>...<tip>`, `git range-diff <old-range> <new-range>`, and stable patch IDs can help locate candidates. These commands do not replace inspection of the target and source diffs, especially after a squash. Examine merge resolutions, reversions, renamed paths, binaries and generated outputs that ship.
- Check the last successfully merged PR head against the current source tip. New commits may have been pushed after merge. On a branch that mixes landed and unlanded work, produce a residual list by file or commit and verify it on the integration target.
- Validate differently for code, configuration, content, and deployment. For example: check that an integration test runs on the target, that a migration order is safe, or that the actual assets are part of a release contract. Do not substitute a differently configured local app for a production check.
- If the work is superseded, show what replaced it and what was intentionally retired. If change intent or ownership is unclear, keep the branch and name the minimum decision needed. Prioritize a narrow integration PR over a catch-all merge.
