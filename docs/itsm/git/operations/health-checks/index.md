---
tags:
  - git
  - operations
description: "What to check on GitLab and GitHub Enterprise Server each day, week and month, and how to check one repository for damage."
---
# Git — Health Checks

<div class="kb-summary">
What to check each day, week and month on a Git server, and in one repository.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
d: "Each day\nservices, backup, disk"
w: "Each week\nerrors, runners"
m: "Each month\nupdate, restore test"
d -> w
w -> m
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** admin on the server. For one repository, a clone is enough
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Each Day

| Check | Where | Good |
|---|---|---|
| Is GitLab ready? | [check-gitlab.sh](../scripts/index.md#check-a-gitlab-server) | *OK: all checks passed* |
| Services | `sudo gitlab-ctl status` | All say `run:` |
| Disk | `df -h /var/opt/gitlab` | Our limit: below 80% |
| Last backup | See below | Less than a day old, normal size |
| Real test | Clone a small test repository | It works |

```bash
sudo gitlab-ctl status
df -h /var/opt/gitlab
df -i /var/opt/gitlab
sudo find /var/opt/gitlab/backups -name '*_gitlab_backup.tar' -mtime -1 -exec ls -lh {} +
```

If `find` shows nothing, there's **no backup from the last day**. `df -i` shows the number of free file entries: a disk can be full with gigabytes free.

## What the GitLab Addresses Really Test

| Address | Tests |
|---|---|
| `/-/health` | Only that the web part runs. **Not the database** |
| `/-/liveness` | Only that Rails isn't stuck |
| `/-/readiness` | Only this server, without the services |
| **`/-/readiness?all=1`** | Database, Redis and Gitaly too. Use this one |

They answer only to computers on the *monitoring allowlist*. By default, that's the server itself. Others get code 404. Add your monitoring server in `/etc/gitlab/gitlab.rb`:

```ruby
gitlab_rails['monitoring_whitelist'] = ['127.0.0.0/8', '<monitoring_ip>']
```

Then run `sudo gitlab-ctl reconfigure`.

## Each Week

- **Admin > Monitoring > Background jobs**: a queue that only grows is a problem
- **Admin > CI/CD > Runners**: which ones are offline?
- **Admin > Monitoring > Health check**
- `sudo gitlab-rake gitlab:check SANITIZE=true`: fix what it says in red
- The date of your certificate, and the size of the largest projects

## Each Month

- Install the [monthly update](../install-upgrade/index.md)
- [Test a restore](../backup-restore/index.md#test-the-restore) on another server
- Look at the admins, tokens and deploy keys. Remove the old ones
- Turn on the automatic repository check: **Admin > Settings > Repository > Repository maintenance**. GitLab then checks each project about once a month, and sends an email if it finds damage

## GitHub Enterprise Server

```bash
ssh -p 122 admin@<server> -- ghe-version
ssh -p 122 admin@<server> -- ghe-check-disk-usage
ssh -p 122 admin@<server> -- ghe-repl-status     # run it on the replica
```

`ghe-repl-status` must say *OK* for each service. Look also at the **Backup Service** page in the Management Console.

## Check One Repository

```bash
git fsck --full --no-dangling
echo "exit code: $?"
```

| Message | What it means |
|---|---|
| Nothing, code 0 | Good |
| `dangling commit` or `dangling blob` | **Normal.** Old work that no branch uses |
| `missing blob`, `broken link`, `object corrupt` | **Damage.** [Don't repair it yet](../../troubleshooting/diagnostics/index.md#damaged-repository) |

On a GitLab server, use its own Git and its own account:

```bash
sudo -u git /opt/gitlab/embedded/bin/git -C /var/opt/gitlab/git-data/repositories/<relative_path> fsck --no-dangling
```

*Detected dubious ownership* means that you used the wrong account. **Don't** add the folder to `safe.directory`: run it as `git`.

## See also

- [Scripts](../scripts/index.md)
- [Backup and Restore](../backup-restore/index.md)
- [Diagnostics](../../troubleshooting/diagnostics/index.md)
