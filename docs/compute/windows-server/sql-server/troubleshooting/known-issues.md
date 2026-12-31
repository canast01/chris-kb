---
tags:
  - troubleshooting
  - sql-server
  - windows-server
  - known-issues
description: "SQL Server error codes and messages: what they mean and what to check for sign-in, availability groups, blocking and damage."
---
# Microsoft SQL Server — Known Issues and Error Codes

<div class="kb-summary">
Look up a SQL Server error, see what it means, and what to check first.

*Applies to: SQL Server 2019 / 2022 / 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
e: "Error number"
q: "Which kind?" {shape: diamond}
a: "Connection\nand sign-in"
b: "Availability\ngroups"
c: "Speed and space"
d: "Damaged data"
e -> q
q -> a: "18456, 4060"
q -> b: "35250, 1480"
q -> c: "1205, 9002, 701"
q -> d: "823, 824, 825"
```

## Before you begin

- Write down the **number, state and full message**. The state often says more than the text.
- Read the error log:

```sql
EXEC sp_readerrorlog 0;                      -- the current log
EXEC sp_readerrorlog 0, 1, N'Login failed';  -- only lines with this text
```

- These are common errors, **not bugs in one version**. For bugs, see the [release notes](../release-notes.md) and Microsoft's page for your cumulative update.

## Connection and sign-in

| Error | What it means | Check first |
|---|---|---|
| 10061 `actively refused` | The server answered, but nothing listens on that port | Is SQL Server running? Is TCP/IP on in SQL Server Configuration Manager? Is it the right port? |
| 26 `Error Locating Server/Instance Specified` | The client can't find the named instance | SQL Server Browser and UDP 1434, or connect with `server,port` |
| 18456 `Login failed for user` | The sign-in was refused | The **reason in the server's error log**. The client only gets a general message |
| 18456 for `NT AUTHORITY\ANONYMOUS LOGON` | A user's sign-in couldn't be passed on to a second server | The SPN and Kerberos delegation, below |
| 4060 `Cannot open database` | The login works, but not for this database | Is the database online? Does the login have a user in it? Is the name right? |
| `certificate chain was issued by an authority that is not trusted` | A newer driver checks the certificate | [Drivers encrypt by default](../architecture/integrations.md#new-drivers-encrypt-by-default) |

### Check the SPN

Kerberos needs one correct service principal name (SPN) on the account that runs SQL Server:

```cmd
setspn -Q MSSQLSvc/sql01.example.com:1433
setspn -X
```

The first command shows who has it. The second looks for duplicates. If it's **missing**, a domain admin adds it:

```cmd
setspn -S MSSQLSvc/sql01.example.com:1433 EXAMPLE\svc_sql
```

Use `-S`, because it checks for a duplicate first. If the SPN is on the **wrong account**, remove it there before you add it.

## Availability groups

| Error or state | What it means | Check first |
|---|---|---|
| `NOT SYNCHRONIZING` | The secondary doesn't get changes, or data movement is suspended | The query below, then the endpoint port between the replicas |
| 35250 `connection to the primary replica is not active` | A database can't join, because the replicas can't talk | Is the endpoint started on both? Is its port open? Does each service account have `CONNECT` on it? |
| 1480 | A replica changed role | This is information. Find **why** at the same time in the cluster log |
| No automatic failover | One condition wasn't met | [The conditions](../architecture/how-it-works.md#always-on-availability-groups) |
| Listener doesn't answer after a failover | Its IP address or name isn't online, or DNS is old | The listener's resources in Failover Cluster Manager, and its port |

```sql
-- run on the primary
SELECT ar.replica_server_name, DB_NAME(d.database_id) AS db, d.synchronization_state_desc,
       d.is_suspended, d.suspend_reason_desc, d.log_send_queue_size, d.redo_queue_size
FROM sys.dm_hadr_database_replica_states AS d
JOIN sys.availability_replicas AS ar ON ar.replica_id = d.replica_id;
```

!!! danger "Don't force a failover to fix this"
    A forced failover can **lose data**. Try it only when the primary is really gone and the data's owner agrees.

## Speed and space

| Error or wait | What it means | Check first |
|---|---|---|
| `LCK_M_...` waits | A session waits for another one's lock | Find the first blocker, below |
| 1205 deadlock | Two sessions blocked each other, and SQL Server stopped one | The app should try again. Look at the deadlock graph in the `system_health` session |
| 9002 log is full | The transaction log can't grow | `log_reuse_wait_desc` in `sys.databases`. Often a missing **log backup** |
| 701 not enough memory | A query or the server ran out of memory | `max server memory`, other programs, and large queries |
| `PAGELATCH_UP` or `PAGELATCH_EX` on `2:...` pages | Sessions compete for pages in tempdb | [The number and size of tempdb files](../architecture/design-standards.md#tempdb) |

```sql
-- the sessions that wait, and who blocks them
SELECT session_id, blocking_session_id, wait_type, wait_time, wait_resource
FROM sys.dm_exec_requests WHERE blocking_session_id <> 0;
```

Follow `blocking_session_id` until you reach a session that nobody blocks. **Ask its owner before you use `KILL`.** The rollback can take as long as the work did, or longer.

## Damaged data

| Error | What it means |
|---|---|
| 823 | Windows reported an error when SQL Server read or wrote the file |
| 824 | The page was read, but its content is wrong |
| 825 | A read worked only after several tries. **An early warning that the disk may fail** |

1. Keep all backups. Stop any job that deletes old ones.
2. Run `DBCC CHECKDB (N'YourDatabase') WITH NO_INFOMSGS;` and save the whole result.
3. Ask the storage team to check the disks.
4. **Restore from a good backup.** `REPAIR_ALLOW_DATA_LOSS` is the last choice, because it can delete data.

## Verify

The problem is fixed when the same action works from the **same client**, and the error log shows no new entry for it.

Nothing here was run on a real SQL Server.

Sources: [18456](https://learn.microsoft.com/en-us/sql/relational-databases/errors-events/mssqlserver-18456-database-engine-error),
[35250](https://learn.microsoft.com/en-us/sql/relational-databases/errors-events/mssqlserver-35250-database-engine-error),
[SPNs](https://learn.microsoft.com/en-us/sql/database-engine/configure-windows/register-a-service-principal-name-for-kerberos-connections),
[blocking](https://learn.microsoft.com/en-us/troubleshoot/sql/database-engine/performance/understand-resolve-blocking),
[9002](https://learn.microsoft.com/en-us/sql/relational-databases/logs/troubleshoot-a-full-transaction-log-sql-server-error-9002),
[823](https://learn.microsoft.com/en-us/sql/relational-databases/errors-events/mssqlserver-823-database-engine-error),
[824](https://learn.microsoft.com/en-us/sql/relational-databases/errors-events/mssqlserver-824-database-engine-error),
[825](https://learn.microsoft.com/en-us/sql/relational-databases/errors-events/mssqlserver-825-database-engine-error),
[DBCC CHECKDB](https://learn.microsoft.com/en-us/sql/t-sql/database-console-commands/dbcc-checkdb-transact-sql)

---

## See also

- [SQL Server — Common Issues](common-issues.md)
- [Windows Server — Known Issues](../../troubleshooting/known-issues.md)
- [Active Directory — Known Issues](../../active-directory/troubleshooting/known-issues.md)
