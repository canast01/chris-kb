---
tags:
  - linux
  - troubleshooting
search:
  boost: 1.5
description: "How to get help for PostgreSQL: what not to touch, what to collect, what to do when transaction IDs run out, and how to open a case."
---
# PostgreSQL — Escalation

<div class="kb-summary">
What to leave alone, what to collect, and where to get help for PostgreSQL.

*Applies to: PostgreSQL 15 to 19 on RHEL / Ubuntu LTS. Support for 14 ended 2026-11-12*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
s: "1. Stop changing things"
c: "2. Collect logs\nand write the story"
o: "3. Open the case"
p: "Production down?\nAlso call"
s -> c -> o -> p
```

## Before you begin

- **Rights:** the Linux user `postgres`, or `sudo`
- **PostgreSQL has no maker that you can call.** You need a contract with a company, for example EDB or Percona. Without one: see [below](#no-contract)
- **Find your last good backup now**

!!! danger "Logs can contain secrets"
    Logs and query lists can hold passwords, keys and customer data. Ask your security team what you may send. Use only the upload of the case, never email or chat. Was a password sent by mistake? Tell the security team at once, and change it.

## 1. Don't Make It Worse

| Don't | Do |
|---|---|
| **Delete files in `pg_wal`** | The data is lost if you do. Find out [why the disk is filling up](common-issues.md#the-disk-is-filling-up) |
| Run `pg_resetwal` | Only as the **very last** step, with an expert. Afterwards, the data can be wrong ([manual](https://www.postgresql.org/docs/current/app-pgresetwal.html)) |
| Run `VACUUM FULL` now | It locks the table, and needs space for a full copy |
| Use `kill -9` on a process | `SELECT pg_cancel_backend(<pid>);` stops only the query |
| Restart after `PANIC`, without a copy | Copy the log first. With damaged data, also copy the whole folder while the server is off |

### "must be vacuumed within … transactions"

PostgreSQL is running out of transaction numbers. At the end it accepts **no more changes**. What to do, from the [manual](https://www.postgresql.org/docs/current/routine-vacuuming.html#VACUUM-FOR-WRAPAROUND):

1. Find what holds it back: forgotten prepared transactions, very old sessions, and old replication slots.

    ```sql
    SELECT gid, prepared, database FROM pg_prepared_xacts ORDER BY prepared;
    SELECT pid, usename, state, age(backend_xmin) FROM pg_stat_activity
    WHERE backend_xmin IS NOT NULL ORDER BY 4 DESC LIMIT 5;
    SELECT slot_name, active, age(xmin), age(catalog_xmin) FROM pg_replication_slots;
    ```

2. End them, after you asked the owner. Delete a slot only if nobody needs it any more.
3. As a superuser, in the database from the message, run a **plain** `VACUUM`:

    ```sql
    VACUUM;
    ```

4. Look if the number goes down:

    ```sql
    SELECT datname, age(datfrozenxid) FROM pg_database ORDER BY 2 DESC;
    ```

**Don't use** `VACUUM FULL` or `VACUUM FREEZE` here. The first one fails, and the second one does more work than needed. You also don't need to stop the server.

## 2. Collect

These commands only read. Run them as `postgres`:

```bash
mkdir -p /tmp/case && chmod 700 /tmp/case && cd /tmp/case
psql -c "SELECT version();" > version.txt
psql -c "SELECT name, setting FROM pg_settings WHERE source <> 'default';" > settings.txt
# Where is the log? On Ubuntu, mostly /var/log/postgresql
psql -c "SHOW data_directory;" -c "SHOW log_directory;"
# Who is working, and who blocks whom?
psql -x -c "SELECT pid, state, now() - query_start AS runs_for, wait_event_type, pg_blocking_pids(pid) AS blocked_by, left(query, 200) AS query FROM pg_stat_activity WHERE state <> 'idle';" > sessions.txt
# Replicas and slots
psql -x -c "SELECT * FROM pg_stat_replication;" -c "SELECT * FROM pg_replication_slots;" > replication.txt
df -h > disk.txt
```

Add the log from the time of the problem.

**Write down the story.** This saves the most time:

```text
Product and exact version:
Problem, in one sentence:
Started at (with time zone):
Last time it worked:
What changed in the 24 hours before:
What we tried, and what happened:
Who and what is affected:
```

## 3. Open the Case

| Company | Where |
|---|---|
| EDB | [techsupport.enterprisedb.com](https://techsupport.enterprisedb.com/) |
| Percona | [my.percona.com](https://my.percona.com/) |
| Crunchy Data | Now part of Snowflake. Use the address from your contract |
| Red Hat, Ubuntu | If you have PostgreSQL from there, and support for it |
| Cloud (RDS, Azure, Google) | In the console of the cloud |

1. Title: what is broken, and for how many. Example: *PostgreSQL 16: no writes to table orders, checkout is down*
2. Choose the severity, and paste your story. Upload the files.
3. **Production is down?** Choose the highest severity, and also call. The number and the answer times are in your contract.

### No Contract?

Ask on the mailing list [pgsql-general](https://www.postgresql.org/list/), or find a [company](https://www.postgresql.org/support/professional_support/). **The list is public:** remove all names, addresses and data first.

## Verify resolution

- [ ] `pg_isready` says *accepting connections*
- [ ] No session waits for a lock for long
- [ ] All replicas are back, and no slot is left over
- [ ] The disk has more than 20% free
- [ ] A **new backup** exists, and the program works
- [ ] The cause is written down, and who prevents it next time

## See also

- [PostgreSQL — Diagnostics](diagnostics.md)
- [PostgreSQL — Common Issues](common-issues.md)
