# AxolDad Prune

**Prune the branch. Keep the work.**

A Git workflow skill for coding agents. It finds changes that never reached the project, verifies what did, and turns a crowded branch list into decisions you can trust.

![A Git branch diagram showing active work, integrated work, and work in a verified archive](assets/branch-proof.svg)

**Read-only by default.** Age tells you where to look, not what to delete.

[Install](#install) · [Run a review](#run-a-review) · [How it decides](#how-it-decides) · [Recovery](#recovery) · [Contribute](#contribute)

## Install

Clone once into your user-level agent skills directory. In compatible agents, the skill is then available across your repositories, without committing anything into them.

```sh
mkdir -p ~/.agents/skills
git clone https://github.com/AxolDad/axoldad-prune.git ~/.agents/skills/axoldad-prune
```

<details>
<summary>Windows PowerShell</summary>

```powershell
New-Item -ItemType Directory -Force "$HOME/.agents/skills" | Out-Null
git clone https://github.com/AxolDad/axoldad-prune.git "$HOME/.agents/skills/axoldad-prune"
```

</details>

Requires Git. Python 3 is needed only if you use the optional local inventory helper. To update, pull with `--ff-only` in the skill checkout.

## Run a review

Open your project in your coding agent and invoke `$axoldad-prune`:

> Review this repository’s local and remote branches. Show what reached the target, what is still unique, and what should be kept, integrated, or archived. Don’t merge or delete anything.

A good report names the target and exact commits, identifies active and protected work, and leads with work worth rescuing. It distinguishes **verified** from **needs review**.

For a local-only first pass, run this from the installed skill directory:

```sh
python scripts/inventory.py --repo /path/to/repo --base origin/main
```

The helper reads Git refs, worktrees, and ancestry. It neither fetches nor modifies the repo. Remote-tracking data can be stale; the agent checks the host, reviews actual changes, and runs relevant tests separately.

## How it decides

| Decision | Evidence |
| --- | --- |
| **Keep** | Active, protected, checked out, depended on, or not yet understood. |
| **Integrate** | Useful work is still unique. Land the smallest complete change rather than merging the whole branch by default. |
| **Archive** | Work should leave the active queue but remain recoverable at a verified location. |
| **Prune candidate** | The exact work is integrated or explicitly retired, recovery is verified, and no active dependency remains. |

**Ancestry is a useful proof, not the only proof.** Squash merges, rebases, and cherry-picks need content-level review. If some work landed and some didn’t, the skill identifies what remains instead of marking the whole branch done.

## Recovery

Before removal, record the ref, exact commit, and verified recovery location. A reflog, raw SHA, or remote-tracking name is not a backup. Once the archive is available and its commit verified, restore to a new branch:

```sh
git branch recovered/topic <verified-commit-sha>
```

Merging, archiving, and pruning are separate actions. The skill checks for a newer push or a newly active worktree before an authorized deletion. Remote deletion requires authorization for the named ref and exact commit. Install and review do not prune anything.

Read the [skill](SKILL.md), [integration evidence guide](references/integration.md), or [recovery runbook](references/recovery.md) for the full procedure.

## Contribute

Test the helper in disposable repositories:

```sh
python -B -m unittest discover -s tests -v
```

Useful contributions include reproducible history shapes and better reconciliation evidence, not broader delete defaults.
