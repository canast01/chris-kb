---
tags:
  - windows
  - operations
description: "SQL Server procedures: fail over an availability group or cluster, end a blocking session, check databases, maintain indexes and shrink a log."
---
# SQL Server — Procedures

<div class="kb-summary">
Step-by-step SQL Server jobs: fail over, clear blocking, check for damage, and look after indexes and logs.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: down
q: "Is the secondary SYNCHRONIZED?" {shape: diamond}
a: "Fail over with no data loss"
r: "Is the primary still working?" {shape: diamond}
b: "Fix the sync first"
c: "Get help: data can be lost"
q -> a: "Yes"
q -> r: "No"
r -> b: "Yes"
r -> c: "No"
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** `sysadmin` in SQL Server, and cluster administrator rights for a failover
- **Changes:** get approval, agree on a time, and check that you have a tested backup
- **Names:** replace anything in `<angle brackets>` with your own value

## Fail Over an Availability Group

**On the secondary** that will take over:

1. Check that every database is ready. All of them should show `1`:

    ```sql
    SELECT cs.database_name, cs.is_failover_ready
    FROM sys.dm_hadr_database_replica_cluster_states AS cs
    JOIN sys.dm_hadr_availability_replica_states AS rs ON rs.replica_id = cs.replica_id
    WHERE rs.is_local = 1;
    ```

2. Check that the logins and jobs the apps need are on this server too. A normal availability group doesn't copy them
3. Fail over:

    ```sql
    ALTER AVAILABILITY GROUP [<group>] FAILOVER;
    ```

4. Connect through the **listener**, and check that it reaches the new primary
5. Test the apps

Do this in SQL Server, **not in Failover Cluster Manager**. The cluster doesn't know whether the data is in sync.

!!! danger "A forced failover can lose data"
    It's only for a disaster. Get approval from the business, then follow [Microsoft's steps](https://learn.microsoft.com/en-us/sql/database-engine/availability-groups/windows/perform-a-forced-manual-failover-of-an-availability-group-sql-server).

## Move a Failover Cluster Instance

This is a different setup: one copy of the data, on shared storage. Moving it **stops SQL Server and starts it again** on the other node.

```powershell
Get-ClusterNode
Get-ClusterGroup
Move-ClusterGroup -Name "SQL Server (<instance>)" -Node <target_node>
```

## End a Blocking Session

1. Find out who is blocking whom:

    ```sql
    SELECT r.session_id, r.blocking_session_id, r.wait_type,
           r.wait_time / 1000 AS wait_seconds, LEFT(t.text, 100) AS query
    FROM sys.dm_exec_requests AS r
    CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) AS t
    WHERE r.blocking_session_id <> 0;
    ```

2. Follow the chain to the first session, the one that nobody blocks. See who it is:

    ```sql
    SELECT session_id, login_name, host_name, program_name, status,
           open_transaction_count, last_request_start_time
    FROM sys.dm_exec_sessions WHERE session_id = <id>;
    ```

3. Ask its owner to finish or cancel the work
4. If you have approval, run `KILL <id>;`. It undoes the session's open transaction

Undoing a big change can take a long time. See how far it is with `KILL <id> WITH STATUSONLY;`. **Don't restart SQL Server to speed it up.**

## Check a Database for Damage

```sql
DBCC CHECKDB (N'<database>') WITH NO_INFOMSGS;
```

- No output means that it found no errors
- It adds a lot of load, so run it at a quiet time. `PHYSICAL_ONLY` is quicker, but checks less, so still run the full check regularly
- Run it on each replica. A clean primary doesn't prove that a secondary is clean

If it finds errors, see [Damaged data](../troubleshooting/common-issues.md#damaged-data).

## Look After Indexes and Statistics

Microsoft advises against rebuilding indexes just because they passed a fixed limit such as 30%. **Try updating the statistics first.** It costs much less, and often gives the same improvement:

```sql
UPDATE STATISTICS dbo.<table>;
```

If that doesn't help, look at the table's indexes:

```sql
SELECT i.name, ps.avg_fragmentation_in_percent, ps.avg_page_space_used_in_percent, ps.page_count
FROM sys.dm_db_index_physical_stats(DB_ID(), OBJECT_ID(N'dbo.<table>'), NULL, NULL, 'SAMPLED') AS ps
JOIN sys.indexes AS i ON i.object_id = ps.object_id AND i.index_id = ps.index_id;
```

| Command | Effect |
|---|---|
| `ALTER INDEX <index> ON dbo.<table> REORGANIZE;` | People can keep working. You can stop it without losing progress |
| `ALTER INDEX <index> ON dbo.<table> REBUILD;` | **Blocks the table**, and needs space for a second copy |
| `... REBUILD WITH (ONLINE = ON);` | Blocks much less. Needs Enterprise or Developer edition |

Both write a lot to the log, which also has to reach every replica.

## Shrink a Log File Once

Only do this after something unusual made the log grow. First [find out why](../troubleshooting/common-issues.md#the-log-is-full) and fix it. Then, after a log backup:

```sql
USE [<database>];
SELECT name, size / 128 AS size_mb FROM sys.database_files WHERE type_desc = 'LOG';
DBCC SHRINKFILE (N'<log_name>', <size_in_mb>);
```

Don't schedule this, and don't shrink data files as routine work. They grow again, and shrinking data files scatters the indexes.

## Verify

- The change you made is there, and the apps work
- Every database is `ONLINE`, and every replica is healthy
- The error log has no new errors

## See also

- [SQL Server — Health checks](health-checks.md)
- [SQL Server — CLI reference](cli-reference.md)
- [Index maintenance (microsoft.com)](https://learn.microsoft.com/en-us/sql/relational-databases/indexes/reorganize-and-rebuild-indexes)
