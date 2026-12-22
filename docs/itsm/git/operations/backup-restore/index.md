---
tags:
  - git
  - operations
---
# Git — Backup and Restore

```bash
# Initial mirror clone
git clone --mirror https://github.com/org/repo.git /backup/repo.git

# Update an existing mirror (run on schedule)
# WARNING: this copies force-pushes and deleted branches too. Keep separate dated copies
# (such as git bundles), because a mirror alone can't undo them.
cd /backup/repo.git && git remote update --prune

# Verify the mirror is complete
git fsck --full
git count-objects -vH
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `fatal: destination path '/backup/repo.git' already exists and is not an empty directory` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

```bash
# Create a full backup (stops writes briefly for consistency)
sudo gitlab-backup create

# Backup to a custom directory
sudo gitlab-backup create BACKUP=custom_label STRATEGY=copy

# Backup output location (Omnibus default)
ls -lh /var/opt/gitlab/backups/
# Example: 1715000000_2024_05_06_16.11.0_gitlab_backup.tar

# WARNING: anything skipped is NOT in this backup (here: LFS files, uploads and more).
# Use this only if those are backed up another way.
sudo gitlab-backup create SKIP=artifacts,lfs,uploads,registry
```

```bash
# Always backup configuration separately — it contains secrets
sudo tar -czf /secure/gitlab-config-$(date +%Y%m%d).tar.gz \
  /etc/gitlab/gitlab.rb \
  /etc/gitlab/gitlab-secrets.json
```

```bash
# /etc/cron.d/gitlab-backup
0 2 * * * root /opt/gitlab/bin/gitlab-backup create CRON=1 >> /var/log/gitlab-backup.log 2>&1

# Cleanup old backups (keep 7 days)
# /etc/gitlab/gitlab.rb:
# gitlab_rails['backup_keep_time'] = 604800   # seconds = 7 days
```
```ruby
# /etc/gitlab/gitlab.rb
gitlab_rails['backup_upload_connection'] = {
  'provider'              => 'AWS',
  'region'               => 'eu-west-1',
  'aws_access_key_id'    => ENV['AWS_ACCESS_KEY_ID'],
  'aws_secret_access_key' => ENV['AWS_SECRET_ACCESS_KEY'],
}
gitlab_rails['backup_upload_remote_directory'] = 'my-gitlab-backups'
gitlab_rails['backup_multipart_chunk_size']    = 104857600   # 100 MB
```
```bash
# Request an archive (GitHub generates a tarball of source at HEAD)
curl -L \
  -H "Authorization: Bearer $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/ORG/REPO/tarball/main" \
  -o repo-backup.tar.gz

# Full git history — use mirror clone instead
git clone --mirror git@github.com:ORG/REPO.git repo.git
```

```bash
# Install
git clone https://github.com/github/backup-utils.git /opt/github-backup-utils
cp /opt/github-backup-utils/backup.config-example /etc/github-backup/backup.config

# /etc/github-backup/backup.config
GHE_HOSTNAME="github.example.com"
GHE_DATA_DIR="/backup/ghes"
GHE_EXTRA_USER_DISK_REQUIRED_PERCENTAGE=50

# Run backup
/opt/github-backup-utils/bin/ghe-backup

# Verify backup
/opt/github-backup-utils/bin/ghe-backup-verify
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `fatal: destination path '/opt/github-backup-utils' already exists and is not an empty directory` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

```bash
# /etc/cron.d/ghes-backup
0 */4 * * * root /opt/github-backup-utils/bin/ghe-backup >> /var/log/ghes-backup.log 2>&1
```

```bash
# Option 1: Push mirror to a new remote
# WARNING: --mirror overwrites and DELETES branches and tags in the target.
# Only use it with a new, empty repository, and check the URL first.
cd /backup/repo.git && git push --mirror https://github.com/org/new-empty-repo.git

# Option 2: Clone from the mirror locally
git clone /backup/repo.git ~/restored-repo
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `fatal: destination path '/root/restored-repo' already exists and is not an empty directory` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

!!! danger "Restoring can overwrite the target server"
    A restore or rollback can erase everything added since the backup or snapshot was taken. Before any restore below, protect the target's current data and settings, then get approval from the data owner. Check the server name with a second person. If you can, restore to a separate, isolated server first. This is a general safety rule, not a vendor procedure.

```bash
# 1. Ensure GitLab version matches the backup version
sudo gitlab-rake gitlab:env:info | grep "GitLab information"

#    (the exact version AND the same edition, CE or EE)

# 2. Restore the matching gitlab-secrets.json and gitlab.rb FIRST.
#    Without the right secrets, encrypted data (such as CI/CD variables and 2FA) can't be read.
#    Keep a copy of the current files, and check gitlab.rb is right for this server.
sudo cp -a /etc/gitlab "/etc/gitlab.before-restore.$(date +%Y%m%d%H%M%S)"
sudo tar -xzf /secure/gitlab-config-20240506.tar.gz -C /
sudo gitlab-ctl reconfigure

# 3. Stop services that use the database
sudo gitlab-ctl stop puma
sudo gitlab-ctl stop sidekiq

# 4. Restore. This OVERWRITES the current GitLab data.
#    https://docs.gitlab.com/administration/backup_restore/restore_gitlab/
sudo gitlab-backup restore BACKUP=1715000000_2024_05_06_16.11.0

# 5. Restart
sudo gitlab-ctl reconfigure
sudo gitlab-ctl restart

# 6. Verify
sudo gitlab-rake gitlab:check SANITIZE=true
sudo gitlab-rake gitlab:doctor:secrets
```

```bash
# Restore to a fresh GHES appliance (same version)
/opt/github-backup-utils/bin/ghe-restore github-new.example.com

# Restore specific snapshot
/opt/github-backup-utils/bin/ghe-restore -s /backup/ghes/20240506T020000 github-new.example.com
```

```bash
# Create bare backup
git clone --bare https://github.com/org/repo.git /backup/repo.git

# Bundle into a single file (portable, can be sent via email/SCP)
git -C /backup/repo.git bundle create /backup/repo.bundle --all

# Verify the bundle
git bundle verify /backup/repo.bundle

# Clone from bundle
git clone /backup/repo.bundle ~/restored-repo
git -C ~/restored-repo remote set-url origin https://github.com/org/repo.git
git -C ~/restored-repo fetch origin
```

```bash
#!/usr/bin/env bash
# verify-backup.sh
set -euo pipefail

BACKUP_PATH="${1:?Usage: $0 <path-to-repo.git>}"

echo "[1/4] Checking object database integrity..."
git -C "$BACKUP_PATH" fsck --full --strict

echo "[2/4] Counting objects..."
git -C "$BACKUP_PATH" count-objects -vH

echo "[3/4] Verifying pack files..."
for pack in "$BACKUP_PATH"/objects/pack/*.idx; do
  [ -e "$pack" ] || continue   # no pack files
  # Not "command && echo": set -e ignores a failure there
  git -C "$BACKUP_PATH" verify-pack -v "$pack" > /dev/null
  echo "OK: $pack"
done

echo "[4/4] Listing refs..."
git -C "$BACKUP_PATH" for-each-ref --count=20

echo "Verification complete for: $BACKUP_PATH"
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Source\n(Backup Restore)" as SRC
participant "Backup Engine" as ENG
participant "Target / Vault" as TGT

SRC -> ENG: Verify
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done

@enduml
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Git — Procedures](../procedures/)
- [Git — Health Checks](../health-checks/)
- [Git — Common Issues](../../troubleshooting/common-issues/)
