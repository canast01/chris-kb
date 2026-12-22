---
tags:
  - jira
  - operations
---
# Jira — Backup and Restore

```bash
# Jira Data Center makes XML backups with its built-in backup service.
# Set it up in the Jira admin area, and check that new files are being created:
# https://confluence.atlassian.com/adminjiraserver/backing-up-data-938847673.html
# XML backups don't include attachments, so also back up the database and shared home.
```

```cron
# /etc/cron.d/jira-backup
0 1 * * * jira /opt/scripts/pg-backup-jira.sh >> /var/log/jira-backup.log 2>&1
```
```bash
#!/bin/bash
# filesystem-backup.sh
# Stop on any error, so a failed copy never becomes "latest"
set -euo pipefail
SHARED_HOME="/var/atlassian/application-data/jira/shared"
BACKUP_DIR="/backup/jira/filesystem"
TIMESTAMP=$(date +%Y%m%d-%H%M%S)

# If the shared home is not mounted, stop instead of backing up an empty folder
[ -d "${SHARED_HOME}/data" ] || { echo "ERROR: shared home is not mounted" >&2; exit 1; }
mkdir -p "${BACKUP_DIR}"

# Unchanged files are hard links to the previous backup (rsync warns on the first run)
rsync -av \
  --link-dest="${BACKUP_DIR}/latest" \
  "${SHARED_HOME}/" \
  "${BACKUP_DIR}/${TIMESTAMP}/"

# Update "latest" symlink
ln -snf "${BACKUP_DIR}/${TIMESTAMP}" "${BACKUP_DIR}/latest"

# Create a compressed archive for off-site transfer
tar -czf "${BACKUP_DIR}/jira_fs_${TIMESTAMP}.tar.gz" \
  -C "${BACKUP_DIR}" "${TIMESTAMP}"

echo "Filesystem backup complete: ${BACKUP_DIR}/${TIMESTAMP}"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ln: failed to create symbolic link '/backup/jira/filesystem/latest': File exists` | Check what `latest` is before you change it. It could be a real folder with backups in it. If so, **don't remove it**. |

![Jira — Backup and Restore — Diagram](../../../../assets/itsm-jira-operations-backup-restore-diagram.svg)
```bash
#!/bin/bash
# snapshot-backup.sh — database + LVM snapshot backup (run as root)
# For a matching database and files, stop Jira on ALL nodes first.
# Watch the snapshot's free space: if it fills up, it can't be used.
set -euo pipefail

DB_HOST="db.example.com"
VG="vg_jira"
LV="lv_shared"
SNAP_NAME="lv_shared_snap_$(date +%Y%m%d%H%M%S)"
SNAP_SIZE="50G"
MOUNT_POINT="/mnt/jira-snap"
STAMP=$(date +%Y%m%d-%H%M%S)
DB_FILE="/backup/jira/db/jira_${STAMP}.pgdump"
FS_FILE="/backup/jira/fs/jira_fs_${STAMP}.tar.gz"
SNAP_CREATED=false; MOUNTED=false

# Always remove the snapshot, even after an error
cleanup() {
  rc=$?
  if $MOUNTED; then umount "$MOUNT_POINT" || rc=1; fi
  if $SNAP_CREATED; then
    lvremove -f "/dev/${VG}/${SNAP_NAME}" || { echo "ERROR: remove snapshot ${SNAP_NAME} by hand" >&2; rc=1; }
  fi
  exit "$rc"
}
trap cleanup EXIT

mkdir -p "$MOUNT_POINT" "$(dirname "$DB_FILE")" "$(dirname "$FS_FILE")"

# 1. Snapshot the files
lvcreate -L "$SNAP_SIZE" -s -n "$SNAP_NAME" "/dev/${VG}/${LV}"
SNAP_CREATED=true

# 2. Back up the database, and check that the file can be read
PGPASSWORD="${JIRA_DB_PASSWORD}" pg_dump -h "$DB_HOST" -U jira -Fc -f "$DB_FILE" jiradb
[ -s "$DB_FILE" ]
pg_restore --list "$DB_FILE" > /dev/null

# 3. Archive the snapshot (XFS also needs "-o ro,nouuid")
mount -o ro "/dev/${VG}/${SNAP_NAME}" "$MOUNT_POINT"
MOUNTED=true
[ -n "$(ls -A "$MOUNT_POINT")" ] || { echo "ERROR: snapshot is empty" >&2; exit 1; }
tar -czf "$FS_FILE" -C "$MOUNT_POINT" .
tar -tzf "$FS_FILE" > /dev/null

echo "Backup files created: $DB_FILE and $FS_FILE"
```

```text title="Expected output"
Output varies. The last line gives the two backup files.
```

```bash
# All nodes
systemctl stop jira

# Verify no Jira processes remain
ps aux | grep -i jira | grep -v grep
```

```bash
# Jira must be stopped on ALL nodes. The old database is renamed, not dropped,
# so you can go back to it. Check that there is enough free space for both.
( set -euo pipefail
DB_HOST="db.example.com"
BACKUP_FILE="/backup/jira/db/<backup-file>.pgdump"
OLD_DB="jiradb_old_$(date +%Y%m%d%H%M)"

# Restore into a new database first. If this fails, the current one is unchanged.
pg_restore --list "$BACKUP_FILE" > /dev/null
psql -v ON_ERROR_STOP=1 -h "$DB_HOST" -U postgres -d postgres \
  -c "CREATE DATABASE jiradb_new OWNER jira ENCODING 'UTF8' TEMPLATE template0;"
PGPASSWORD="${JIRA_DB_PASSWORD}" pg_restore --exit-on-error -h "$DB_HOST" -U jira \
  -d jiradb_new --jobs 4 --no-acl --no-owner "$BACKUP_FILE"

# Check the restored data, then switch the names
read -r -p "Restored data checked? Type yes to switch: " OK
[ "$OK" = "yes" ]
psql -v ON_ERROR_STOP=1 -1 -h "$DB_HOST" -U postgres -d postgres \
  -c "ALTER DATABASE jiradb RENAME TO $OLD_DB;" \
  -c "ALTER DATABASE jiradb_new RENAME TO jiradb;"
echo "Old database kept as $OLD_DB. Remove it only after Jira has been checked."
)
```

```text title="Expected output"
Output varies. The last line gives the name of the old database.
```

```bash
# Jira must be stopped on ALL nodes. Use files from the same backup as the database.
# The new files are unpacked and checked before the current ones are moved aside.
( set -euo pipefail
HOME_DIR="/var/atlassian/application-data/jira"
ARCHIVE="/backup/jira/fs/<backup-file>.tar.gz"
NEW="$HOME_DIR/shared_new"
OLD="$HOME_DIR/shared_old_$(date +%Y%m%d%H%M)"

if mountpoint -q "$HOME_DIR/shared"; then
  echo "The shared home is a mount, so it can't be renamed. Restore it with your storage tools." >&2
  exit 1
fi
[ ! -e "$NEW" ] || { echo "ERROR: $NEW already exists" >&2; exit 1; }
tar -tzf "$ARCHIVE" > /dev/null
mkdir "$NEW"
tar -xzf "$ARCHIVE" -C "$NEW"
[ -d "$NEW/data" ] || { echo "ERROR: no data folder in the backup" >&2; exit 1; }
chown -R jira:jira "$NEW"
mv "$HOME_DIR/shared" "$OLD"
mv "$NEW" "$HOME_DIR/shared"
echo "Old files kept in $OLD"
)
```

```text title="Expected output"
Output varies. The last line shows where the old files are.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `rm: remove write-protected regular file in '/var/atlassian/application-data/jira/shared/'?` | **Stop. Don't force a delete.** The restore steps above don't delete the shared folder. Keep all the files and find out which command showed this message. |

```bash
# Start first node only
systemctl start jira

# Monitor startup logs
tail -f /opt/atlassian/jira/logs/catalina.out
```
```text
INFO  [main] Jira starting up...
INFO  [main] Jira has been successfully started
```
```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
curl -u admin -X POST \
  "https://jira.example.com/rest/api/2/reindex" \
  -H "Content-Type: application/json" \
  -d '{"type": "FOREGROUND"}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# Check cluster node registration
psql -h db.example.com -U jira -d jiradb \
  -c "SELECT node_id, node_name, status, last_heartbeat FROM clusternodeinfo;"

# Verify issue count matches backup
psql -h db.example.com -U jira -d jiradb \
  -c "SELECT COUNT(*) FROM jiraissue;"

# Health endpoint
curl -s https://jira.example.com/status | python3 -m json.tool
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# Start additional nodes after primary is healthy
systemctl start jira   # on jira-app-02, jira-app-03
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Source\n(Jira)" as SRC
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

- [Jira — Procedures](../procedures/)
- [Jira — Health Checks](../health-checks/)
- [Jira — Common Issues](../../troubleshooting/common-issues/)
