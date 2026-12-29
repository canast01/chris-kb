---
tags:
  - github-actions
  - operations
description: "What to check in GitHub Actions each day, week and month: failed and waiting runs, runners, disk space, versions, secrets and costs."
---
# GitHub Actions — Health Checks

<div class="kb-summary">
What to look at each day, week and month, and what is normal.

*Applies to: GitHub Actions on GitHub.com. GitHub Enterprise Server can be different*
</div>

```d2
direction: right
s: "GitHub itself\nworks?"
f: "Failed runs?"
q: "Waiting runs?"
r: "Runners\nonline?"
s -> f -> q -> r
```

!!! note "What was checked"
    The facts come from GitHub's documentation and changelog, read in December 2026. The commands and scripts that only read were tested on a real repository. **The examples that deploy, or that change settings, were not run.** Try them in a test repository first.

## Before you begin

- **Access:** read access for the runs. Admin for runners and secrets
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `OWNER/REPO`, with your own value

## Run This Routine

```bash
curl -fsS https://www.githubstatus.com/api/v2/components.json | jq -r '.components[] | select(.name=="Actions") | .status'
gh run list --status failure --limit 10
gh run list --status queued --limit 10
gh run list --status waiting --limit 10
gh api repos/OWNER/REPO/actions/runners --jq '.runners[] | {name, status, busy, version}'
```

| Check | Good | If not |
|---|---|---|
| GitHub | `operational` | Wait. Don't change your workflows |
| Failed runs | None on the main branch | [Find the cause](../../troubleshooting/diagnostics/index.md) |
| Queued runs | Gone after some minutes | [The job waits](../../troubleshooting/common-issues/index.md#the-job-waits) |
| Waiting runs | Someone knows about them | They need an approval |
| Runners | `online` | [The runner is offline](../../troubleshooting/common-issues/index.md#the-runner-is-offline) |

You can do the same with [a script](../scripts/index.md).

## On Your Own Runner

```bash
cd <runner-folder>
sudo ./svc.sh status
df -h .
du -sh _work _diag
ls -lt _diag | head -5
```

| Check | Good |
|---|---|
| Service | `active (running)` |
| Free disk | More than 20%. This is our own rule. Builds with containers need much more |
| Newest log | From today, if there were jobs |

GitHub deletes a runner that didn't connect for **14 days**. For an *ephemeral* runner, it's 1 day.

!!! danger "Never delete files in `_work` while a job runs"
    A folder can look old and still be in use. Do it like this:

    1. Stop the service with `sudo ./svc.sh stop`. **This breaks a job that is running**, so check first that `busy` is `false`.
    2. Look at what is there. Delete only folders of repositories that you know.
    3. Start it again with `sudo ./svc.sh start`.

    Cleaning up at the end of each job, or a new machine for each job, is better.

## Each Week

- [ ] Look at the pull requests from Dependabot for actions
- [ ] Workflows that fail **often**, even if they pass the second time. Repair them, or people stop looking at red checks
- [ ] Workflows that are off: `gh workflow list --all`

## Each Month

- [ ] Read the [changelog](https://github.blog/changelog/label/actions/), and compare it with our [Release Notes](../../release-notes.md)
- [ ] Runner versions: [when do they stop?](../../release-notes.md#how-long-does-a-runner-version-work)
- [ ] Secrets that nobody changed for a long time: `gh secret list` shows the date. GitHub **doesn't** know when a password ends, so keep your own list
- [ ] Costs and free minutes: **Settings > Billing and licensing** of the account or organization
- [ ] Who can approve production? Are they still the right people?

## See also

- [Install & Upgrade](../install-upgrade/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
