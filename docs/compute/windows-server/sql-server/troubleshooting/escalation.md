---
tags:
  - troubleshooting
  - windows
search:
  boost: 1.5
description: "How to get help from Microsoft for SQL Server: what not to touch, what to collect with SQL LogScout, when to force a failover, and how to open the case."
---
# SQL Server — Escalation

<div class="kb-summary">
What to leave alone, what to collect, and how to open a case for SQL Server.

*Applies to: SQL Server 2019 / 2022 on Windows Server*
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

- **Rights:** `sysadmin` in SQL Server, and administrator on Windows
- **A login** for Microsoft support that is linked to your contract. Test it before you need it
- **Find your last good backup now.** You may need it soon

!!! danger "Logs can contain secrets"
    Logs and query lists can hold passwords, keys and customer data. Ask your security team what you may send. Use only the upload of the case, never email or chat. Was a password sent by mistake? Tell the security team at once, and change it.

## 1. Don't Make It Worse

| Don't | Do |
|---|---|
| Repair with `REPAIR_ALLOW_DATA_LOSS` | **Restore the last good backup.** The repair can lose more data than that. It's only for the case that there is no backup ([Microsoft](https://learn.microsoft.com/en-us/sql/t-sql/database-console-commands/dbcc-checkdb-transact-sql)) |
| Detach a database that is `SUSPECT` | Leave it. Read the error log, and repair the disk first |
| Restart again and again | Each start makes a new error log, and the oldest is deleted. Copy the logs first |
| Force a failover to be quick | Read the next part |
| Shrink files | Add space, or find out [why the log is full](common-issues.md#the-log-is-full) |

### Move an Availability Group

**The main server still works?** Then nothing is lost. On the other server:

```sql
-- Only when all databases are SYNCHRONIZED
ALTER AVAILABILITY GROUP [AG1] FAILOVER;
```

**The main server is gone?** A forced failover **can lose data**. Before you do it:

- [ ] The main server is really **off**. If not, programs may still write to it
- [ ] The cluster has quorum
- [ ] You take the server that was synchronized last
- [ ] The owner of the data agreed, in writing

```sql
ALTER AVAILABILITY GROUP [AG1] FORCE_FAILOVER_ALLOW_DATA_LOSS;
```

Afterwards, **all other copies stand still**. Before you resume them, check if they hold data that is missing now. Source: [Forced failover](https://learn.microsoft.com/en-us/sql/database-engine/availability-groups/windows/perform-a-forced-manual-failover-of-an-availability-group-sql-server).

## 2. Collect

**The best way is Microsoft's own tool, SQL LogScout.** It asks what the problem is, and collects everything for it. Get it from [GitHub](https://github.com/microsoft/SQL_LogScout/releases), and choose *AlwaysOn* or *GeneralPerf* ([Microsoft](https://learn.microsoft.com/en-us/troubleshoot/sql/tools/sql-support-troubleshooting-diagnostic-tools)).

**No time for that?** These commands only read:

```sql
SELECT @@VERSION;
-- Databases that are not online
SELECT name, state_desc FROM sys.databases WHERE state <> 0;
-- Where is the error log? Copy this file, and ERRORLOG.1 to .6
SELECT SERVERPROPERTY('ErrorLogFileName');
-- Who blocks whom?
SELECT session_id, blocking_session_id, wait_type, wait_time / 1000 AS wait_seconds
FROM sys.dm_exec_requests WHERE blocking_session_id > 0;
-- How full are the logs?
DBCC SQLPERF(LOGSPACE);
-- Availability groups
SELECT ar.replica_server_name, rs.role_desc, rs.connected_state_desc, rs.synchronization_health_desc
FROM sys.dm_hadr_availability_replica_states rs
JOIN sys.availability_replicas ar ON ar.replica_id = rs.replica_id;
```

And the logs of Windows:

```powershell
New-Item -ItemType Directory C:\temp -Force | Out-Null
wevtutil epl Application C:\temp\Application.evtx
wevtutil epl System C:\temp\System.evtx
```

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

1. Sign in at [engagecenter.microsoft.com](https://engagecenter.microsoft.com/). It replaced Services Hub in 2026 ([Microsoft](https://learn.microsoft.com/en-us/services-hub/support/faq)).
2. Choose the product: **SQL Server**. Describe the problem, and choose **Create support request**.
3. Title: what is broken, and for how many. Example: *SQL Server 2022: database orders is SUSPECT after a disk error, no orders possible*
4. Choose the severity, and write **why**. Paste your story.
5. Upload the files in the case.

**No contract?** You can buy help for one case there. That works only with a personal Microsoft account ([Microsoft](https://learn.microsoft.com/en-us/partner-center/benefits/mpn-benefits-technical-support)).

**How fast do they answer?** That depends on your contract. Look it up **now**, and write it in your emergency plan, with the phone number.

**Production is down?** Choose the highest severity, and also [call](https://support.microsoft.com/help/4051701/global-customer-service-phone-numbers). Somebody on your side must be reachable all the time.

## 4. It Goes Too Slowly

- Write in the case what the delay costs: people, orders, money
- Did it get worse? Ask for a higher severity
- With a Unified contract, call your Customer Success Account Manager

## Verify resolution

- [ ] All databases show `ONLINE`
- [ ] All replicas are `CONNECTED` and `HEALTHY`
- [ ] `DBCC CHECKDB` finds no errors, if data was damaged
- [ ] A **new full backup** exists
- [ ] The program works, tested by a person who uses it
- [ ] The cause is written down, and who prevents it next time

## See also

- [SQL Server — Diagnostics](diagnostics.md)
- [SQL Server — Common Issues](common-issues.md)
