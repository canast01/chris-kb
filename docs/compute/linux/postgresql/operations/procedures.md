---
tags:
  - linux
  - operations
description: "PostgreSQL procedures: vacuum and analyze, rebuild indexes, add extensions and roles, end a stuck session, add a replica and fail over."
---
# PostgreSQL — Procedures

<div class="kb-summary">
Step-by-step PostgreSQL jobs: clean up tables, rebuild indexes, add roles and replicas, and fail over safely.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "The primary is down"
b: "Make sure it can't take writes"
q: "Is the replica up to date?" {shape: diamond}
c: "Promote the replica"
d: "Ask the owner about lost data"
e: "Point the apps at it"
f: "Rebuild the old server as a replica"
a -> b
b -> q
q -> c: "Yes"
q -> d: "No"
d -> c
c -> e
e -> f
```

!!! note "What was checked"
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** the `postgres` account, or a role with the rights for the job
- **Changes:** get approval, agree on a time, and check that you have a tested backup
- **Names:** replace anything in `<angle brackets>` with your own value

## Clean Up Tables

PostgreSQL's autovacuum does this by itself. **Leave it on.** See which tables have the most dead rows:

```sql
SELECT relname, n_dead_tup, n_live_tup, last_autovacuum, last_autoanalyze
FROM pg_stat_user_tables
ORDER BY n_dead_tup DESC LIMIT 20;
```

Clean one table while people work:

```sql
VACUUM (ANALYZE, VERBOSE) <schema>.<table>;
```

This lets PostgreSQL reuse the space. It usually doesn't give disk space back.

!!! danger "VACUUM FULL blocks everyone"
    It blocks all reads and writes on the table, and needs free space for a full copy. **Don't use it when the disk is nearly full.** Version 19 adds `REPACK (CONCURRENTLY)`, which blocks only for a short time at the end. Read its limits first.

## Rebuild an Index

```sql
REINDEX INDEX CONCURRENTLY <schema>.<index>;
```

People can read and write while it runs, but it needs extra disk space. If it fails, it leaves an invalid index behind. Find those with:

```sql
SELECT indexrelid::regclass AS index_name
FROM pg_index WHERE NOT indisvalid;
```

If the name ends in `_ccnew`, drop that index and try again. A rebuild that's still running also shows up here, so check first.

## Add an Extension

```sql
SELECT name, default_version, installed_version
FROM pg_available_extensions WHERE name = 'pg_stat_statements';
CREATE EXTENSION pg_stat_statements;
```

`pg_stat_statements` also has to be in `shared_preload_libraries`, and that needs a **restart**. Extensions are added to one database at a time.

## Add a Role

Follow [Access control](../security/access-control.md). Set the password with `\password <role>` in `psql`, so it isn't saved in the history or the server log.

## End a Stuck Session

1. Find out who is blocking whom:

    ```sql
    SELECT pid, usename, application_name, state,
           now() - xact_start AS open_for,
           pg_blocking_pids(pid) AS blocked_by, left(query, 80) AS query
    FROM pg_stat_activity
    WHERE cardinality(pg_blocking_pids(pid)) > 0 OR state = 'idle in transaction';
    ```

2. Ask the owner of the session that's blocking
3. Try to cancel only its query with `SELECT pg_cancel_backend(<pid>);`
4. If that isn't enough, use `SELECT pg_terminate_backend(<pid>);`. It disconnects the session and undoes its open transaction

**Never use `kill -9` on a PostgreSQL process.** It makes the whole server restart its sessions.

## Add a Replica

1. On the primary, create a role with `LOGIN REPLICATION`, and allow it in `pg_hba.conf` for the replica's address only
2. On the replica, stop PostgreSQL and check that its data folder is empty
3. Copy the primary:

    ```bash
    sudo -u postgres pg_basebackup -h <primary> -U <replication_role> \
      -D <data_folder> -X stream -P -R
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

4. Start PostgreSQL on the replica
5. On the primary, check that `pg_stat_replication` shows it as `streaming`

`-R` creates the `standby.signal` file and saves the connection settings.

## Fail Over to a Replica

!!! danger "Two primaries can lose data"
    First make sure the old primary is off, or can't accept writes, and **can't come back by itself**. If you use Patroni, repmgr or a cloud service, use its own failover instead.

1. On the replica, check what it has received and applied:

    ```sql
    SELECT pg_is_in_recovery(), pg_last_wal_receive_lsn(),
           pg_last_wal_replay_lsn(), pg_last_xact_replay_timestamp();
    ```

2. Changes the replica never received are lost. Tell the owner the time of the last change, and get approval
3. Promote it:

    ```sql
    SELECT pg_promote();
    ```

4. Check that `SELECT pg_is_in_recovery();` now returns `f`
5. Point the apps at the new primary
6. Rebuild the old server as a replica, or use `pg_rewind`. **Don't just start it**

For a planned switch, stop the apps, then stop the primary cleanly. Check that the replica has everything before you promote it.

## Verify

- The change you made is there, and the apps work
- The server log has no new errors
- Replicas show as `streaming` in `pg_stat_replication`
- After a failover, a new full backup finished

## See also

- [PostgreSQL — Health checks](health-checks.md)
- [PostgreSQL — CLI reference](cli-reference.md)
- [PostgreSQL — Common issues](../troubleshooting/common-issues.md)
