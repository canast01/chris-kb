---
tags:
  - confluence
  - operations
description: "Back up the Confluence database and home folders, check the files, restore everything or one space, and test the backup on another server."
---
# Confluence — Backup and Restore

<div class="kb-summary">
How to back up Confluence, restore it, and prove that the backup works.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
db: "Database"
fs: "Home folders"
b: "Backup"
t: "Test restore"
db -> b: "1. first"
fs -> b: "2. then"
b -> t: "3. every three months"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a user that can read both home folders, and the database account
- **Changes:** the backup only reads. **A restore replaces data**
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

## What to Save

| What | Why |
|---|---|
| Database | Pages, comments, people, rights, settings, apps |
| Shared home, and the local home of one node | Attachments, `confluence.cfg.xml` |
| **`secrets-config.yaml`, `keys/`, `secured/`** in the shared home | Without these, a restored Confluence can't read its own passwords |
| Program folder: `conf/server.xml`, `bin/setenv.sh` | Your own settings |
| OpenSearch, if you use it | It needs its own snapshot |
| S3, if attachments are there | Turn on versions for the bucket |

You don't need `index/`, `journal/`, `thumbnails/` and `viewfile/`. Confluence makes them again.

!!! warning "The daily XML file is not enough"
    Confluence can write a ZIP file into `<home>/backups` each night. Atlassian doesn't recommend it as your main backup. It leaves out the apps that you installed, and it's slow for big sites. A cluster or a mirrored disk isn't a backup either: a deleted page is gone everywhere.

Source: [backup strategy](https://confluence.atlassian.com/doc/production-backup-strategy-38797389.html).

## Back Up

**Tested** with stand-ins for PostgreSQL. Put the database password into `~/.pgpass` with `chmod 600`.

```bash
#!/bin/bash
# backup-confluence.sh: back up the Confluence database (PostgreSQL) and the files
# Run it on one node, as a user that can read both home folders. Confluence can stay on.
# In a cluster, set SHARED_HOME. Without a cluster, leave it empty.
# The database password comes from ~/.pgpass (chmod 600), so it's not in this file.
# The script never deletes anything. A file that ends in .partial is not finished: don't use it.
# Exit codes: 0 = all files are complete and readable, anything else = this backup failed
set -euo pipefail
umask 077                                   # the files contain secrets
DB_HOST=${DB_HOST:-db.example.com}
LOCAL_HOME=${LOCAL_HOME:-/var/atlassian/application-data/confluence}
SHARED_HOME=${SHARED_HOME:-}
TARGET=${TARGET:-/backup/confluence}

[ -s "$LOCAL_HOME/confluence.cfg.xml" ] || { echo "STOP: $LOCAL_HOME/confluence.cfg.xml is missing" >&2; exit 1; }
[ -z "$SHARED_HOME" ] || [ -s "$SHARED_HOME/confluence.cfg.xml" ] || { echo "STOP: $SHARED_HOME/confluence.cfg.xml is missing. Is it mounted?" >&2; exit 1; }
[ -d "$TARGET" ] || { echo "STOP: $TARGET is missing. Is it mounted?" >&2; exit 1; }
# An empty folder can mean that the shared home is not mounted. With S3, set ATTACHMENTS=s3
[ "${ATTACHMENTS:-files}" = s3 ] || [ -d "${SHARED_HOME:-$LOCAL_HOME}/attachments" ] \
  || { echo "STOP: no attachments folder in ${SHARED_HOME:-$LOCAL_HOME}. Is it mounted?" >&2; exit 1; }
DIR=$TARGET/$(date +%Y%m%d-%H%M%S)
mkdir "$DIR.partial"                        # the whole folder gets its real name at the end

# 1. Database first. Files that people add later are then extra, not missing
pg_dump -w -h "$DB_HOST" -U confluence -Fc -f "$DIR.partial/db.pgdump" confluence
pg_restore --list "$DIR.partial/db.pgdump" > /dev/null

# 2. Files. Left out: things that Confluence can make again, and old XML backups
save() { # NAME FOLDER
  local f=$DIR.partial/$1.tar.gz rc=0
  tar -czf "$f" --exclude=./index --exclude=./journal --exclude=./temp --exclude=./logs \
    --exclude=./plugin-cache --exclude=./bundled-plugins --exclude=./thumbnails --exclude=./viewfile \
    --exclude=./backups --exclude=./restore -C "$2" . || rc=$?
  # Linux (GNU) tar gives 1 if a file changed while it was read, and 2 for real errors
  [ "$rc" -le 1 ] || { echo "STOP: tar failed ($rc)" >&2; exit 1; }
  [ "$rc" -eq 0 ] || echo "Note: some files changed during the backup. See the messages above." >&2
  tar -tzf "$f" > /dev/null
}
save local "$LOCAL_HOME"
[ -z "$SHARED_HOME" ] || save shared "$SHARED_HOME"

mv "$DIR.partial" "$DIR"
echo "Backup complete: $DIR"
ls -lh "$DIR"
```

Every night, for example from `cron`:

```text
30 1 * * * SHARED_HOME=/data/confluence/shared TARGET=/backup/confluence /opt/scripts/backup-confluence.sh >> /var/log/confluence-backup.log 2>&1
```

- Copy the folder to **another place**. Someone who breaks into Confluence must not be able to delete it
- The files contain secrets and all pages. Encrypt them
- Send an alert if the script doesn't end with 0, or if there's no new folder

## Restore Everything

!!! danger "Everything newer than the backup is lost"
    Ask the owner first. If only a few pages are missing, look in the **trash** of the space, or restore one space.

1. Stop Confluence on **all** nodes, and a separate Synchrony cluster
2. Rename the current shared home and local homes. Don't delete them
3. Unpack the files into new, empty folders:

    ```bash
    sudo mkdir /data/confluence/shared
    sudo tar -xpzf /backup/confluence/<date>/shared.tar.gz -C /data/confluence/shared
    ```

4. Restore the database with the script below
5. Check that `secrets-config.yaml`, `keys/` and `secured/` are there, and that the user of Confluence owns all files. **Do this before the first start**
6. Start **one** node. It builds the search index, and this can take hours
7. [Check](#verify) it. Then start the other nodes, one after the other

**Tested** with stand-ins:

```bash
#!/bin/bash
# restore-db.sh: restore a Confluence database next to the current one, then switch the names
# Usage: ./restore-db.sh /backup/confluence/<date>/db.pgdump   (Confluence must be stopped on ALL nodes)
# The current database is renamed, not deleted, so you can go back to it.
set -euo pipefail
FILE=${1:?Usage: $0 <backup-file>}
DB_HOST=${DB_HOST:-db.example.com}
DB_LOCALE=${DB_LOCALE:-en_US.utf8}          # must be a UTF-8 locale, not C
OLD=confluence_old_$(date +%Y%m%d%H%M)
admin() { psql -w -v ON_ERROR_STOP=1 -h "$DB_HOST" -U postgres -d postgres "$@"; }

pg_restore --list "$FILE" > /dev/null       # stops here if the file is damaged
# If confluence_new already exists, this stops. Find out what it is before you do anything
admin -c "CREATE DATABASE confluence_new OWNER confluence ENCODING 'UTF8' LC_COLLATE '$DB_LOCALE' LC_CTYPE '$DB_LOCALE' TEMPLATE template0;"
pg_restore -w --exit-on-error --no-owner --no-acl -h "$DB_HOST" -U confluence -d confluence_new "$FILE"

echo "Current pages in the restored database:"
psql -w -v ON_ERROR_STOP=1 -h "$DB_HOST" -U confluence -d confluence_new -Atc \
  "SELECT count(*) FROM content WHERE contenttype = 'PAGE' AND prevver IS NULL AND content_status = 'current';"
read -r -p "Is this number right, and is Confluence stopped on all nodes? Type SWITCH: " OK || OK=""
[ "$OK" = "SWITCH" ] || { echo "Not switched. confluence is unchanged, confluence_new is still there."; exit 2; }

# Both renames work, or none. They fail if something is still connected
admin -1 -c "ALTER DATABASE confluence RENAME TO $OLD;" -c "ALTER DATABASE confluence_new RENAME TO confluence;"
echo "Done. The database from before is $OLD. Keep it until Confluence is checked."
```

It asks you to compare the number of pages before it changes anything. Later, delete the old database only after you're sure.

## Restore One Space

1. Restore your backup on a **separate** server. It must not send mail. See [how to make a copy](../install-upgrade/index.md#3-test-on-a-copy)
2. There, open **General Configuration > Backup and restore**, and create a backup of this space
3. On the real server, choose **Restore site or spaces > Space**

- Both servers should run the same version. You can't restore into an **older** one
- If the space still exists on the real server, you must first delete it there. **Back up the database and this space before that**
- Groups don't come with the space. Create missing ones first, or nobody can open the locked pages
- From 11.0, uploading the file from your computer is off. Copy it to `<shared_home>/restore/space/` and choose **Restore directory**

!!! danger "Look twice: space or site?"
    A **site** restore replaces **all** pages and people. And if you cancel a site restore while it runs, Confluence can be broken.

Sources: [restore a site](https://confluence.atlassian.com/doc/restore-a-site-152034.html), [back up spaces](https://confluence.atlassian.com/doc/back-up-a-space-or-multiple-spaces-1236929929.html).

## A Second Data Center

Atlassian describes a *cold standby*: a second Confluence that is installed, but **not running**.

- It has the same version
- The database and the shared home are copied to it all the time
- **Never start it for a test with the copied database.** Give it another database and another folder first
- In a real emergency, start one node, let it build the index, then start the others

Source: [disaster recovery](https://confluence.atlassian.com/doc/confluence-data-center-disaster-recovery-790795855.html).

## Verify

After each backup: exit code 0, and a new folder without `.partial` in its name.

Every three months, restore everything on a test server, and write down how long it took. Check:

- You can sign in
- The number of pages is right
- An attachment opens
- A page with restrictions is still restricted

**A backup that nobody has restored is only a hope.**

## See also

- [Scripts](../scripts/index.md)
- [Install and Upgrade](../install-upgrade/index.md)
- [Encryption](../../security/encryption/index.md)
