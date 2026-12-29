---
tags:
  - git
  - operations
description: "Back up Git repositories, GitLab and GitHub Enterprise Server, know what each backup leaves out, and test the restore."
---
# Git — Backup and Restore

<div class="kb-summary">
How to back up repositories and servers, what each backup leaves out, and how to test it.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
g: "Git server"
b: "Backup\nother storage"
s: "Secrets\nkept apart"
t: "Test server\nrestore each month"
g -> b
g -> s
b -> t
s -> t
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** admin on the server
- **Changes:** a restore replaces everything on the target. Use a separate server for tests
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

!!! danger "`git bundle verify` doesn't find a damaged backup"
    We changed one byte in a bundle, and we cut the end off another one. **Both times, `git bundle verify` said that it's okay, with exit code 0.** The clone failed. It checks only the list at the start, not the data. **Only a test restore proves a backup.** Our [script](../scripts/index.md#back-up-repositories) does one each time.

## A Clone or a Mirror Isn't a Backup

- A mirror with `--prune` also copies **deletions**. A branch that someone deletes on the server is gone from the mirror after the next run (tested)
- A normal clone has only your own branches, and no issues or merge requests
- Neither has Git LFS files

Make **dated** copies, and keep several.

## One Repository

```bash
git clone --mirror <address> repo.git
git -C repo.git bundle create "$PWD/repo-$(date +%F).bundle" --all
git clone --mirror "repo-$(date +%F).bundle" test.git && git -C test.git fsck --full
```

If the last line gives no error, the backup works. To get your files from it:

```bash
git clone repo-<date>.bundle restored
git -C restored remote set-url origin <address>
```

If the project uses LFS: `git -C repo.git lfs fetch --all`, and keep the folder `repo.git/lfs` too.

## GitLab

```bash
sudo gitlab-backup create
sudo ls -lh /var/opt/gitlab/backups/
```

If it stops with *file changed as we read it*, use `sudo gitlab-backup create STRATEGY=copy`. It needs up to twice the space.

### What This Backup Leaves Out

| Missing | What to do |
|---|---|
| **`/etc/gitlab/gitlab-secrets.json`** | Without it, CI/CD variables and two-factor sign-in are lost |
| **`/etc/gitlab/gitlab.rb`** | Your settings |
| Certificates in `/etc/gitlab/ssl` and `trusted-certs`, and the SSH host keys | Save them too |
| Files in object storage (S3 and similar) | Use the backup of the storage |
| Server hooks | Copy them |

```bash
sudo gitlab-ctl backup-etc --backup-path /secure/gitlab-config
```

**Keep this copy in another place than the data backup**, and protect it. Whoever has both can read all your secrets.

### Each Night

```text
# /etc/cron.d/gitlab-backup
0 2 * * * root /opt/gitlab/bin/gitlab-backup create CRON=1
```

`CRON=1` shows only errors, and cron sends them by email. Then copy the file to **another** server or storage. To delete old local ones, set `gitlab_rails['backup_keep_time'] = 604800` (7 days) in `gitlab.rb`. This doesn't work if you give the backup your own name with `BACKUP=`.

Above 100 GB of database or about 400 GB of repositories, this command gets too slow. See [large servers](https://docs.gitlab.com/administration/backup_restore/backup_large_reference_architectures/).

## Restore GitLab

!!! danger "A restore erases the database of the target"
    Use a **new, empty** GitLab. If a repository with the same name exists, the restore fails. Get approval before you restore over a production server, and save its current state first.

You need:

- **Exactly** the same version and edition (CE or EE) as the backup
- Free space of at least **three times** the size of the backup file
- `gitlab-secrets.json` from the old server

```bash
# 1. Put the saved secrets and settings in /etc/gitlab. Then:
sudo gitlab-ctl reconfigure

# 2. Put the backup in place
sudo cp <id>_gitlab_backup.tar /var/opt/gitlab/backups/
sudo chown git:git /var/opt/gitlab/backups/<id>_gitlab_backup.tar

# 3. Stop the parts that use the database
sudo gitlab-ctl stop puma
sudo gitlab-ctl stop sidekiq
sudo gitlab-ctl status

# 4. Restore. <id> is the file name without _gitlab_backup.tar
sudo gitlab-backup restore BACKUP=<id>

# 5. Start, and check
sudo gitlab-ctl reconfigure
sudo gitlab-ctl start
sudo gitlab-rake gitlab:check SANITIZE=true
sudo gitlab-rake gitlab:doctor:secrets
```

A test server with real data can send **real emails, webhooks and deployments**. Block its way out in the firewall before you start it.

## GitHub Enterprise Server

| Your version | Use |
|---|---|
| **3.20 and later** | The built-in **Backup Service** in the Management Console |
| 3.21 and earlier | The old *Backup Utilities* on a separate server still work |
| **3.22 and later** | **Only** the built-in service. The old tool is retired |

It needs its own storage volume. For a backup before maintenance:

```bash
ssh -p 122 admin@<server>
ghe-backup
```

**Restore**, on a **new** server. It replaces everything there:

1. The backup can be at most two feature versions older than the server, and never newer
2. If the target was a replica, run `ghe-repl-teardown`. Stopping the replication isn't enough
3. Turn on maintenance mode, and attach the backup volume
4. Run `ghe-restore -s <timestamp>`. Add `-c` to take over the settings, certificates and license too
5. In the Management Console, check all settings and select **Save settings**. Until then, it isn't ready
6. Register your own runners again

Source: [Restoring from a backup](https://docs.github.com/en/enterprise-server@3.23/admin/backing-up-and-restoring-your-instance/restoring-from-a-backup). A replica isn't a backup: it copies mistakes too.

## Test the Restore

Each month, on a separate server. Write down the date, the version and the time it took. Then check:

- [ ] You can sign in, also with two-factor sign-in
- [ ] A clone works, and `git fsck` finds nothing
- [ ] The last commit is as new as you expect
- [ ] A pipeline can read its variables (GitLab: `gitlab:doctor:secrets`)
- [ ] LFS files and attachments open

## See also

- [Scripts](../scripts/index.md)
- [Install and Upgrade](../install-upgrade/index.md)
- [Escalation](../../troubleshooting/escalation/index.md)
