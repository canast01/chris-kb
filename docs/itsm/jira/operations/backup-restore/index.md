---
tags:
  - jira
  - operations
  - backup
search:
  boost: 1.5
description: "Back up the Jira database and shared home, check the files, restore them safely and test the backup on a second server."
---
# Jira — Backup and Restore

<div class="kb-summary">
Back up Jira, restore it without destroying what you have, and test it.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
j: "Jira"
db: "Database"
fs: "Shared home"
b: "Backup folder"
o: "Second place"
t: "Test server"
j -> db
j -> fs
db -> b: "1 first"
fs -> b: "2 then"
b -> o
b -> t: "test restore"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a system user that can read the shared home, and the `jira` database user
- **Changes:** the backup changes nothing in Jira. **The restore replaces all data**
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

## What You Need

| What | Where | Why |
|---|---|---|
| **Database** | PostgreSQL or other | Tickets, people, settings |
| **Shared home** | `<shared_home>` | Attachments, apps, avatars, keys |
| Local home files | `dbconfig.xml`, `cluster.properties`, `jira-config.properties`, and the key files for encrypted passwords | To build a node again |
| Install files | `conf/server.xml`, `bin/setenv.sh` | Your own settings |

- On **one node without a cluster**, the local home is also the shared home
- Attachments in **Amazon S3** aren't in the shared home. Protect the bucket with versioning
- With **OpenSearch**, you can build the index again. Snapshots only save time

!!! warning "The built-in XML backup isn't enough"
    Jira writes one every 12 hours. It has **no attachments**, and for big sites it's slow and may not match. Atlassian recommends the backup tools of the database.

!!! danger "A backup is as secret as Jira"
    It contains all tickets, password hashes and keys. Encrypt it, limit who can read it, and keep one copy where a Jira or server admin can't delete it.

## Back Up

**Tested** with stand-ins for the database tools. Save the database password in `~/.pgpass` (`chmod 600`).

```bash
#!/bin/bash
# backup-jira.sh: back up the Jira database (PostgreSQL) and the shared home
# Run it as a user that can read the shared home. Jira can stay on.
# The database password comes from ~/.pgpass (chmod 600), so it's not in this file.
# Exit codes: 0 = both files are complete and readable, anything else = don't use them
set -euo pipefail
umask 077                                   # the files contain secrets
DB_HOST=${DB_HOST:-db.example.com}
SHARED_HOME=${SHARED_HOME:-/data/jira/sharedhome}
TARGET=${TARGET:-/backup/jira}
STAMP=$(date +%Y%m%d-%H%M%S)
DB_FILE=$TARGET/db-$STAMP.pgdump
FS_FILE=$TARGET/files-$STAMP.tar.gz

# An empty folder can mean that the shared home is not mounted
[ -d "$SHARED_HOME/data" ] || { echo "STOP: $SHARED_HOME/data is missing. Is it mounted?" >&2; exit 1; }
[ -d "$TARGET" ] || { echo "STOP: $TARGET is missing. Is it mounted?" >&2; exit 1; }
trap 'rm -f "$DB_FILE.partial" "$FS_FILE.partial"' EXIT

# 1. Database first. Files that people add later are then extra, not missing
pg_dump -w -h "$DB_HOST" -U jira -Fc -f "$DB_FILE.partial" jiradb
pg_restore --list "$DB_FILE.partial" > /dev/null

# 2. Files. The search index is left out, because Jira can build it again
RC=0
tar -czf "$FS_FILE.partial" --exclude=./caches -C "$SHARED_HOME" . || RC=$?
# GNU tar gives 1 if a file changed while it was read, and 2 for real errors
[ "$RC" -le 1 ] || { echo "STOP: tar failed ($RC)" >&2; exit 1; }
[ "$RC" -eq 0 ] || echo "Note: some files changed during the backup. See the messages above." >&2
tar -tzf "$FS_FILE.partial" > /dev/null

mv "$DB_FILE.partial" "$DB_FILE"
mv "$FS_FILE.partial" "$FS_FILE"
echo "Backup complete:"
ls -lh "$DB_FILE" "$FS_FILE"
```

Every night, for example:

```cron
# /etc/cron.d/jira-backup
0 1 * * * jira /opt/scripts/backup-jira.sh >> /var/log/jira-backup.log 2>&1
```

- Let your monitoring tell you if **no new file** came. A job that doesn't run sends no error
- The script doesn't delete old files. Set a rule for that in your backup system
- If you change apps or settings while it runs, the two files may not match. Before an upgrade, stop Jira first

## Restore

!!! danger "This replaces everything in Jira"
    All changes since the backup are lost. First ask: is only one project or ticket missing? Then restore to a **test server**, and copy it from there.

**1. Stop Jira on all nodes.** Check with `pgrep -u jira -af java`.

**2. Restore the database** next to the current one. The script needs free space for both.

```bash
#!/bin/bash
# restore-db.sh: restore a Jira database next to the current one, then switch the names
# Usage: ./restore-db.sh /backup/jira/db-<date>.pgdump      (Jira must be stopped on ALL nodes)
# The current database is renamed, not deleted, so you can go back to it.
set -euo pipefail
FILE=${1:?Usage: $0 <backup-file>}
DB_HOST=${DB_HOST:-db.example.com}
OLD=jiradb_old_$(date +%Y%m%d%H%M)
admin() { psql -w -v ON_ERROR_STOP=1 -h "$DB_HOST" -U postgres -d postgres "$@"; }

pg_restore --list "$FILE" > /dev/null       # stops here if the file is damaged
# If jiradb_new already exists, this stops. Find out what it is before you do anything
admin -c "CREATE DATABASE jiradb_new OWNER jira ENCODING 'UTF8' LC_COLLATE 'C' LC_CTYPE 'C' TEMPLATE template0;"
pg_restore -w --exit-on-error --no-owner --no-acl -h "$DB_HOST" -U jira -d jiradb_new "$FILE"

echo "Tickets in the restored database:"
psql -w -v ON_ERROR_STOP=1 -h "$DB_HOST" -U jira -d jiradb_new -Atc 'SELECT count(*) FROM jiraissue;'
read -r -p "Is this number right, and is Jira stopped on all nodes? Type SWITCH: " OK || OK=""
[ "$OK" = "SWITCH" ] || { echo "Not switched. jiradb is unchanged, jiradb_new is still there."; exit 2; }

# Both renames work, or none. They fail if something is still connected
admin -1 -c "ALTER DATABASE jiradb RENAME TO $OLD;" -c "ALTER DATABASE jiradb_new RENAME TO jiradb;"
echo "Done. The database from before is $OLD. Keep it until Jira is checked."
```

**3. Put back the shared home**, from the **same** backup. Unpack it into a new folder first:

```bash
sudo mkdir <shared_home>_new
sudo tar -xzf /backup/jira/files-<date>.tar.gz -C <shared_home>_new
sudo ls <shared_home>_new/data        # must show the attachments folder
```

Then switch: rename the current folder to `<shared_home>_old`, and the new one to `<shared_home>`. If the shared home is a **mounted** disk, you can't rename it. Then switch the mount, or use a snapshot of your storage. The files must belong to the `jira` user.

**4. Start one node.** The index is now wrong. Open **System > Indexing** and run a **Full re-index**.

**5. Check it**, then start the other nodes one by one.

## Test the Backup

A backup that nobody restored is only a hope. Do this every three months, and before each big upgrade.

!!! danger "A copy of Jira sends real mails and calls real systems"
    **Before the first start** of the copy:

    - Remove the `#` before `DISABLE_NOTIFICATIONS` in `<install>/bin/setenv.sh`. This stops mail in both directions
    - Block the way out in the firewall. Webhooks, automation rules and app links would still work
    - Give the copy its **own** database, shared home and `dbconfig.xml`. Check this twice

1. Restore both files on the test server
2. Start it, and build the index
3. Change the base URL, so that nobody confuses the two
4. Compare: number of tickets, three old attachments, the newest ticket
5. Write down the time. That's how long a real restore takes

The copy holds real data. Protect it like the real one, or delete it after the test. See [Atlassian's guide](https://confluence.atlassian.com/adminjiraserver/creating-a-test-environment-for-jira-966063324.html).

## Verify

```bash
ls -lht /backup/jira | head -4                                  # new, and about the same size as before
pg_restore --list /backup/jira/db-<date>.pgdump | wc -l         # hundreds of lines
tar -tzf /backup/jira/files-<date>.tar.gz | grep -c attachments  # not 0, unless you use S3
```

After a restore: [check-jira.sh](../scripts/index.md#check-jira) finds no problem, and old attachments open.

## See also

- [Install and Upgrade](../install-upgrade/index.md)
- [How It Works](../../architecture/how-it-works/index.md)
- [Scripts](../scripts/index.md)
