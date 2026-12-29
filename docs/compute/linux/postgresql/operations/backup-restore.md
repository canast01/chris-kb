---
tags:
  - linux
  - operations
description: "Back up PostgreSQL, check the backup, restore it to a test server and recover to a point in time with pgBackRest or built-in tools."
---
# PostgreSQL — Backup Restore

<div class="kb-summary">
Back up a PostgreSQL server, prove the backup works, and go back to a point in time without touching production.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "Full backup"
b: "Archive every WAL file"
c: "Copy it to another place"
d: "Restore on a test server"
q: "Is the data right?" {shape: diamond}
e: "Write down the date and time taken"
f: "Fix the backup now"
a -> b
b -> c
c -> d
d -> q
q -> e: "Yes"
q -> f: "No"
```

!!! note "What was checked"
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** the `postgres` Linux account, and a separate test server for restores
- **Changes:** backups add load. **A restore replaces data**, so never test one on a live server
- **Names:** replace anything in `<angle brackets>` with your own value

## Pick a Method

| Method | Good for | Can go back to a point in time? |
|---|---|---|
| `pg_dump` | One database, or moving to a new version | No, only to when the dump started |
| `pg_basebackup` plus WAL archiving | The whole server | Yes |
| pgBackRest | The whole server, with schedules, encryption and checks | Yes |

WAL is PostgreSQL's log of every change. To go back to a point in time you need a full backup **and** every WAL file after it.

## Check the Backups

```bash
sudo -u postgres pgbackrest --stanza=<stanza> info
sudo -u postgres pgbackrest --stanza=<stanza> check
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`info` lists the backups. `check` proves that WAL files reach the backup storage. **Neither one proves that a restore works.**

Check archiving on the primary too:

```sql
SELECT last_archived_wal, last_archived_time, last_failed_wal, last_failed_time
FROM pg_stat_archiver;
```

If the last failure is newer than the last success, archiving is broken. WAL files then pile up until the disk is full. **Never delete files from `pg_wal` by hand.** Fix the archiving instead.

## Take a Backup without pgBackRest

```bash
pg_basebackup -h <host> -U <replication_role> -D <empty_folder> -X stream -P
pg_verifybackup <empty_folder>
```

```text title="Expected output"
backup successfully verified
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`pg_verifybackup` finds missing or changed files. PostgreSQL's guide says you should still do test restores.

## Test a Restore

Use a **separate test server** with the same major version and nothing you need in the data folder.

1. Install PostgreSQL and pgBackRest, and give the server **read-only** access to the backup storage
2. Check the host name. Then check that PostgreSQL is stopped and its data folder is empty
3. Restore with archiving turned off, so the copy can't write to production's archive:

    ```bash
    hostname
    sudo -u postgres pgbackrest --stanza=<stanza> --archive-mode=off restore
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

4. Start PostgreSQL. Compare the tables, row counts and newest records with what you expect
5. Write down the date and how long it took. That's your real recovery time

The copy holds real data. Keep other people and apps away from it, and delete it when you finish.

## Go Back to a Point in Time

Do this on a new server, not on top of the damaged one.

```bash
sudo -u postgres pgbackrest --stanza=<stanza> --archive-mode=off \
  --type=time "--target=2026-12-20 23:38:56+00" --target-action=pause restore
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- Pick a time **just before** the mistake, and include the time zone
- `pause` lets you look at the data first. If the time is wrong, restore again with another one
- When the data is right, run `SELECT pg_wal_replay_resume();` to finish
- **Turn archiving back on** and take a new full backup before the server goes live

To get back one table, restore like this. Then copy the table out with `pg_dump -t <table>`.

## Verify

- `pgbackrest info` shows a recent backup with status `ok`
- `pg_stat_archiver` shows a recent success and no newer failure
- A test restore worked, and someone checked the data

## See also

- [PostgreSQL — Procedures](procedures.md)
- [PostgreSQL — Health checks](health-checks.md)
- [Continuous archiving (postgresql.org)](https://www.postgresql.org/docs/current/continuous-archiving.html)
- [pgBackRest user guides](https://pgbackrest.org/user-guide-index.html)
