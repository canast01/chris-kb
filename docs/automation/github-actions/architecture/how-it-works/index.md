---
tags:
  - architecture
  - github-actions
description: "How GitHub Actions works: events, workflows, jobs, steps and runners, what jobs share, the order of runs, and the limits."
---
# GitHub Actions — How It Works

<div class="kb-summary">
What happens between a push and a green check: events, workflows, jobs, steps and runners.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: down
e: "Event\npush, pull request,\nschedule, button"
w: "Workflow\na YAML file"
a: "Job: build\nrunner 1"
b: "Job: test\nrunner 2"
d: "Job: deploy\nrunner 3"
e -> w: starts
w -> a
w -> b
a -> d: "needs"
b -> d: "needs"
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- You need to know what a [Git](../../../../itsm/git/index.md) repository, a branch and a pull request are
- Nothing on this page changes anything

## The Parts

| Part | What it is |
|---|---|
| **Event** | Something that happens: a push, a pull request, a time, or a person who clicks a button |
| **Workflow** | A YAML file in `.github/workflows/`. It says which events start it, and what to do |
| **Job** | A list of steps on **one** runner. Jobs run **at the same time**, unless you write `needs` |
| **Step** | One command (`run`), or one ready-made action (`uses`) |
| **Runner** | The machine that does the job. GitHub's, or your own |

## What Jobs Share

**Nothing, unless you pass it on.** With GitHub's runners, each job gets a new, clean machine.

| You want to pass | Use |
|---|---|
| A short text, for example a version | `outputs` |
| Files, for example a package | An artifact: `upload-artifact`, then `download-artifact` |
| Downloads that you need each time | A cache. It only saves time: the job must also work **without** it |

On **your own** runner, files from the job before can still be there. This is a risk. See [Hardening](../../security/hardening/index.md#your-own-runners).

## Two Kinds of Runners

| | GitHub's runner | Your own (*self-hosted*) |
|---|---|---|
| Machine | New for each job | The same one, unless you make it *ephemeral* |
| Updates | GitHub does them | You do them |
| Reaches your internal network | Normally no | Yes |
| Longest job | 6 hours | 5 days |
| Public repositories | Yes | **Almost never.** A stranger's pull request could run code on it |

A job stops after **6 hours** on your own runner too, unless you set `timeout-minutes` higher. That's the default.

## One Deployment at a Time

`concurrency` stops two runs from doing the same work at once:

```yaml
concurrency:
  group: deploy-production
  cancel-in-progress: false
  queue: max
```

- **Without `queue: max`, only one run waits.** If a third one comes, GitHub cancels the one that waits. Many people think that all of them wait
- With `queue: max`, up to 100 wait
- Use one group per **target**, such as `deploy-production`. If the branch is in the name, two branches can deploy at the same time
- For tests, use `cancel-in-progress: true` and put the branch in the group. A new push then stops the old test. You can't combine this with `queue: max`

See [GitHub's page about concurrency](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#concurrency).

## What Is Easy to Miss

- **A workflow doesn't start another one with its own token.** If it pushes a commit with `GITHUB_TOKEN`, no `push` workflow starts. This stops endless loops. `workflow_dispatch` and `repository_dispatch` still work
- **A schedule runs only from the default branch**, and it can start late when GitHub is busy. Don't choose the full hour
- **In a public repository, schedules stop after 60 days** without activity
- **A re-run uses the old commit.** To test your fix, push it

## Limits

| Limit | Value |
|---|---|
| Whole run, with waiting and approvals | 35 days |
| Time to approve | 30 days |
| Wait for one of your own runners | 24 hours, then the job fails |
| Jobs in one matrix | 256 |
| Re-runs of one run | 50, within 30 days |
| Cache per repository | 10 GB. Entries that nobody used for 7 days are deleted |
| Logs and artifacts | 90 days, unless you change it |

| Plan | Jobs at once (GitHub's runners) | Artifact storage |
|---|---|---|
| Free | 20 | 500 MB |
| Pro | 40 | 1 GB |
| Team | 60 | 2 GB |
| Enterprise Cloud | 500 | 50 GB |

These are for standard runners. Source: [GitHub's limits](https://docs.github.com/en/actions/reference/limits).

## See also

- [Design Standards](../design-standards/index.md)
- [Integrations](../integrations/index.md)
- [Set up your first workflow](../../deploy/index.md)
