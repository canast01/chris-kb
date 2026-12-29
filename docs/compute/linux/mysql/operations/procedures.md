---
tags:
  - linux
  - operations
description: "MySQL procedures: change big tables safely, end a stuck session, clean up binary logs, resize memory, add a replica and fail over."
---
# MySQL / MariaDB — Procedures

<div class="kb-summary">
Step-by-step MySQL jobs: change tables, clear blocked sessions, add a replica, and fail over safely.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "The source is down"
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
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** a MySQL account with the rights for the job
- **Changes:** get approval, agree on a time, and check that you have a tested backup
- **Names:** replace anything in `<angle brackets>` with your own value

MySQL calls the main server the **source**. Older guides say "master" or "primary".

## Change a Big Table

Tell MySQL how much locking you accept. It then stops with an error instead of blocking people:

```sql
ALTER TABLE <table> ADD COLUMN <column> INT NULL, ALGORITHM=INSTANT;
ALTER TABLE <table> ADD INDEX <index> (<column>), ALGORITHM=INPLACE, LOCK=NONE;
```

- If MySQL says it can't do it that way, **don't just remove the option**. Plan the change for a quiet time, or use `pt-online-schema-change`
- Even a fast change waits for open transactions on the table, and new queries then wait behind it. Look for long transactions first
- Replicas run the same change afterwards, so they can fall behind

## End a Stuck Session

1. Find out who is blocking whom:

    ```sql
    SELECT wait_age, locked_table, waiting_pid, waiting_query,
           blocking_pid, blocking_query
    FROM sys.innodb_lock_waits;
    ```

2. If that's empty, look for sessions waiting for a table lock:

    ```sql
    SELECT object_schema, object_name, waiting_pid, waiting_query, blocking_pid
    FROM sys.schema_table_lock_waits;
    ```

3. Ask the owner of the session that's blocking
4. Try to stop only its query with `KILL QUERY <id>;`
5. If that isn't enough, use `KILL <id>;`. It disconnects the session and undoes its open transaction

Undoing a big change can take a long time. **Don't restart MySQL to speed it up.** It carries on after the restart.

## Give Disk Space Back

After you delete many rows, the file stays the same size. This rebuilds the table:

```sql
OPTIMIZE TABLE <table>;
```

It needs free space for a second copy. People can usually keep working, but a table with a `FULLTEXT` index can't be changed while it's copied.

## Clean Up Binary Logs

**Never delete these files by hand.** Set how long to keep them, in seconds:

```sql
SET PERSIST binlog_expire_logs_seconds = 604800;
```

If you need space sooner:

1. Run `SHOW REPLICA STATUS\G` on **every** replica. Note the oldest `Source_Log_File`
2. Check that newer logs are backed up, and what your backups still need
3. Remove the ones before it: `PURGE BINARY LOGS TO '<oldest_file_needed>';`

A replica that's offline can't tell you what it needs. If you remove its files, you'll have to rebuild it.

## Change the Memory Size

```sql
SET PERSIST innodb_buffer_pool_size = <bytes>;
SHOW STATUS LIKE 'Innodb_buffer_pool_resize_status';
```

This doesn't need a restart, but queries can wait while it happens. Do it at a quiet time, and leave memory for connections and Linux.

## Add a Replica

This uses GTIDs, which give every transaction its own ID. Both servers need `gtid_mode=ON` and `enforce_gtid_consistency=ON`, and each needs a different `server_id`.

1. On the source, create the account:

    ```sql
    CREATE USER '<repl_user>'@'<replica_ip>' IDENTIFIED BY '<password>' REQUIRE SSL;
    GRANT REPLICATION SLAVE ON *.* TO '<repl_user>'@'<replica_ip>';
    ```

2. Copy the source with XtraBackup, and [restore it](backup-restore.md#test-a-restore) on the new server. Then follow [Percona's guide](https://docs.percona.com/percona-xtrabackup/9.7/create-gtid-replica.html) to set `gtid_purged` from the backup's `xtrabackup_binlog_info` file
3. On the replica, connect it to the source:

    ```sql
    CHANGE REPLICATION SOURCE TO
      SOURCE_HOST='<source>', SOURCE_USER='<repl_user>', SOURCE_PASSWORD='<password>',
      SOURCE_AUTO_POSITION=1,
      SOURCE_SSL=1, SOURCE_SSL_CA='<ca_file>', SOURCE_SSL_VERIFY_SERVER_CERT=1;
    START REPLICA;
    SET PERSIST super_read_only = ON;
    ```

4. Check it with `SHOW REPLICA STATUS\G`

## Fail Over to a Replica

!!! danger "Two sources can lose data"
    First make sure the old source is off, or can't accept writes, and **can't come back by itself**. If you use InnoDB Cluster, Orchestrator or a cloud service, use its own failover instead.

These steps are for one-way replication with GTIDs.

1. Pick the replica that has received the most. Compare `Retrieved_Gtid_Set` and `Executed_Gtid_Set` in `SHOW REPLICA STATUS\G`
2. Wait until it has applied everything it received
3. Changes it never received are lost. Tell the owner, and get approval
4. On that replica:

    ```sql
    STOP REPLICA;
    RESET REPLICA ALL;
    SET PERSIST super_read_only = OFF;
    SET PERSIST read_only = OFF;
    ```

    **`RESET REPLICA ALL` removes its connection settings.** Save the output of `SHOW REPLICA STATUS\G` first

5. Point the other replicas at it:

    ```sql
    STOP REPLICA;
    CHANGE REPLICATION SOURCE TO SOURCE_HOST='<new_source>';
    START REPLICA;
    ```

6. Point the apps at the new source
7. Rebuild the old server as a replica. **Don't just start it**

## Verify

- The change you made is there, and the apps work
- Both replication threads say `Yes` on every replica
- The error log has no new errors
- After a failover, a new full backup finished

## See also

- [MySQL — Health checks](health-checks.md)
- [MySQL — CLI reference](cli-reference.md)
- [MySQL — Common issues](../troubleshooting/common-issues.md)
