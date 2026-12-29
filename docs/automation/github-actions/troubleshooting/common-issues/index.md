---
tags:
  - github-actions
  - troubleshooting
search:
  boost: 1.5
description: "Find and fix common GitHub Actions problems: workflow does not start, job waits, runner offline, permission errors, empty secrets and cache."
---
# GitHub Actions — Common Issues

<div class="kb-summary">
Look for your problem here, and go to the right part of the page.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: down
q: "Is there a run\nin the Actions tab?" {shape: diamond}
w: "Has a job started?" {shape: diamond}
n: "The workflow\ndoesn't start"
j: "The job waits"
f: "Look at the first\nred step"
q -> n: "no"
q -> w: "yes"
w -> j: "no"
w -> f: "yes"
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** read access for the logs. Admin for settings and runners
- **Changes:** look first. Before you run a deployment again, check how far it came
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

- **Is it GitHub?** Look at [githubstatus.com](https://www.githubstatus.com/) before you change anything

## The Workflow Doesn't Start

| Cause | Check |
|---|---|
| A mistake in the YAML file | The **Actions** tab shows the file with an error. Run `actionlint` |
| The filter doesn't fit | Compare `branches`, `tags` and `paths` with your push |
| The workflow is off | `gh workflow list --all` |
| Another workflow made the push with `GITHUB_TOKEN` | That's on purpose. Use a [GitHub App](../../security/authentication/index.md#other-repositories-a-github-app) |
| There is no button to start it | The file with `workflow_dispatch` must be on the **default** branch |
| The schedule doesn't run | It must be on the default branch. In a public repository, it stops after 60 days without activity |
| A pull request from a new person | Someone must click **Approve workflows to run** |
| The pull request has a merge conflict | Solve the conflict. `pull_request` workflows don't run before that |
| The commit message has `[skip ci]` | Push another commit |
| `Event '…' is not allowed to trigger Actions workflows` | A [policy](../../security/access-control/index.md#who-may-start-a-workflow) blocks it. Since December 2026, this is normal for `pull_request_target` in public repositories |

## The Job Waits

| The page shows | Cause | Do this |
|---|---|---|
| *Waiting for a runner to pick up this job* | No runner has **all** the labels in `runs-on` | Compare the labels, letter by letter |
| The same, but the labels fit | The runners are busy or offline, or the group doesn't allow this repository | Look at **Settings > Actions > Runners** |
| *Waiting for review* | It needs an approval | **Review deployments** |
| *Pending*, because of concurrency | Another run in the group is working | Wait. Don't cancel a deployment only to be faster |
| Many jobs wait, with GitHub's runners | You reached the limit of your plan | See [the limits](../../architecture/how-it-works/index.md#limits) |

On your own runner, a job that waits for 24 hours fails.

## The Runner Is Offline

On the runner:

```bash
cd <runner-folder>
sudo ./svc.sh status
df -h .
ls -t _diag/Runner_*.log | head -1 | xargs tail -50
```

| You see | Do this |
|---|---|
| The service is stopped | Find out why, then `sudo ./svc.sh start` |
| The disk is full | [Clean up safely](../../operations/health-checks/index.md#on-your-own-runner) |
| Errors about the network | [Test the network](../../architecture/ports.md#verify) |
| The runner isn't in GitHub's list any more | It was offline for more than 14 days. Set it up again |
| **Online, but no jobs** | The version can be too old: [check it](../../release-notes.md#how-long-does-a-runner-version-work) |

## Permission Errors

| You see | Do this |
|---|---|
| `Resource not accessible by integration` | Add the right line in [`permissions`](../../security/access-control/index.md#what-the-job-may-do). For a pull request from a fork, the token can only read. That's on purpose |
| `403` at `git push` | `contents: write` is missing, or a branch rule blocks it |
| `denied` when you push to GHCR | `packages: write` is missing, or the package belongs to another repository |
| `Unable to get ACTIONS_ID_TOKEN_REQUEST_URL` | `id-token: write` is missing |
| `Not authorized to perform sts:AssumeRoleWithWebIdentity` | The rule in AWS doesn't fit. [Compare `sub`](../diagnostics/index.md#oidc-doesnt-work) |

## A Secret Is Empty

1. Is the name right? `gh secret list`
2. Is it in an environment? Then the job needs `environment: <name>`.
3. Is it a secret of the organization? The repository must be on its list.
4. Does the pull request come from a fork, or from Dependabot? Then normal secrets aren't there. Dependabot has its own list.
5. Is it a reusable workflow? The caller must pass it on, with `secrets:`.

## The Cache Doesn't Work

| You see | Cause |
|---|---|
| *Cache not found* in each run | The key changes each time, or the first run failed before it saved the cache |
| A branch can't use the cache of another branch | On purpose. A branch sees only its own cache, and the one of the default branch |
| Old files | The key doesn't have the hash of the lock file |
| A warning that the cache can't be saved | The event is one that strangers can start. It may only read |

## It Worked Yesterday

- `ubuntu-latest` or `windows-latest` moved to a new version. See the [Release Notes](../../release-notes.md)
- An action or a package without a fixed version got an update
- A password, key or certificate ended
- Someone renamed the repository, so OIDC doesn't fit any more

Compare the step **Set up job** of the last good run and the first bad one. It shows the image and the exact version of each action.

## Verify

- [ ] A **new** run with your fix is green
- [ ] You know the cause. If only a second try helped, write it down

## See also

- [Diagnostics](../diagnostics/index.md)
- [Error messages](../known-issues.md)
- [Escalation](../escalation/index.md)
