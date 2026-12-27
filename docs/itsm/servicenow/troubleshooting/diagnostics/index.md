---
tags:
  - servicenow
  - troubleshooting
search:
  boost: 1.5
description: "ServiceNow diagnostics: read transaction times, find slow queries and scripts, active transactions, session debug, MID Server logs and a read-only overview script."
---
# ServiceNow — Diagnostics

<div class="kb-summary">
Where the time goes and where the error comes from: transactions, slow queries, logs and the MID Server. Everything here only reads, unless it says otherwise.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: down

t: "Transaction log:\nwhere is the time?"
s: "SQL time high"
b: "Business rule\ntime high"
n: "Network time high"
w: "Waiting, everything\nis slow"
s1: "Slow Queries"
b1: "Slow Scripts"
n1: "Connection, proxy,\nsize of the page"
w1: "Active Transactions,\njobs"

t -> s -> s1
t -> b -> b1
t -> n -> n1
t -> w -> w1
```

!!! danger "Flowcharts removed: don't use old copies"
    The old flowchart had lost labels and arrows, and the limits in the old table had no source. **Don't use saved or printed copies.**

## Before you begin

- You need: exact time with time zone, user, number of the record or address of the page.
- Is it still happening? Then save evidence first, and repair afterward.
- Compare with a normal day. A single value on its own says little.

## Slow

### 1. Where is the time?

*System Logs > Transactions*. Filter by time, user or address, and sort by response time.

| Column | High value means |
|---|---|
| *SQL time*, *SQL count* | Database: large table, missing index, too many queries |
| *Business rule time* | A script when loading or saving |
| *Network time* | The way to the user |
| *Output length* | The page is too large: too many rows or columns |

The response time also contains waiting. Is it much more than the parts together? Then the request had to wait, often because of other work.

The time in the browser isn't included. If the server is fast and the page is still slow, look at the browser and client scripts.

### 2. Slow queries and scripts

*System Diagnostics > Stats*:

| List | Shows |
|---|---|
| *Slow Queries* | Similar queries together, if they took more than 5 seconds **in total** |
| *Slow Scripts* | Scripts, with their source |
| *Slow Transactions* | Pages and background work |

Sort by total time **and** by average. Something that takes 0.2 seconds but runs a million times costs more than one long query. The lists contain old entries too, so look at when it last happened.

What helps, in this order:

1. Make the query smaller: a better filter, fewer rows, no *contains* on long text.
2. Give the business rule a condition.
3. Index: *Index Suggestion* in the entry. Try it on a test instance, and schedule it. On large tables it can take an hour or more.

**Don't quickly switch off a business rule on production.** It may be calculating prices, checking access or sending alarms. That's a change, with approval.

### 3. What's running at the moment?

*System Diagnostics > Active Transactions (All Nodes)*

!!! warning "Kill changes something"
    *Kill* is meant for background work, not for the work of users. Before that: what is it, who started it, what happens to work that's half done? Will it start again by itself? Write down name, user and time.

## Logs

| Log | Where |
|---|---|
| Errors and warnings | *System Logs > System Log* |
| Transactions | *System Logs > Transactions* |
| Canceled transactions | *System Logs > System Log > Transaction Cancellations* |
| Emails | *System Logs > Emails* |
| Files of the nodes | *System Logs > Utilities > Node Log File Browser* |
| Exchange with MID Servers | *ECC > Queue* |
| Upgrades | *Upgrade History* |

Always limit the **time** first. The log is large, and a query without a time slows down the instance even more.

The *first* error in the period is usually the interesting one. The others often follow from it.

## Watch one session

Debugging shows messages for **your** session. For missing access: *System Security > Debug Security Rules*. For other things, such as data policies: *System Diagnostics > Session Debug*.

1. On a test instance if possible.
2. Switch on only what you need.
3. Repeat the problem, and read the messages. For access rules, a small bug icon next to each field shows which rule decided.
4. **Switch it off again** in the same menu, and sign out.

For problems of another user, administrators can use *Impersonate User*. This is logged, and you see that person's data: only with a reason and a ticket.

## MID Server

### On the instance

- *MID Server > Servers*: status, version, validated.
- *MID Server Issue*: sign-in problems and lack of resources, in plain words.
- *ECC > Queue*: filter by *Agent* and state *error*. *Error string* says why.
- On the MID Server record, you can fetch the logs without signing in on the host.

### On the host

```bash
cd /opt/servicenow/mid/agent                     # adjust the path
ls -l logs/ | head                               # agent0.log.0 is the newest
grep -nE 'WARNING|SEVERE|ERROR' logs/agent0.log.0 | tail -50
tail -50 logs/wrapper.log                        # start, stop, memory, upgrade
df -h . ; free -m ; timedatectl | grep -i synchronized
```

```powershell
Set-Location 'C:\ServiceNow\MID Server\agent'    # adjust the path
Select-String -Path .\logs\agent0.log.0 -Pattern 'WARNING|SEVERE|ERROR' | Select-Object -Last 50
Get-Content .\logs\wrapper.log -Tail 50
```

| In the log | Meaning |
|---|---|
| *User cannot be authenticated or is missing the proper roles* | Password or role of the MID Server user |
| Timeout, connection refused to the instance | Firewall, proxy, DNS |
| Certificate error | Proxy opens the connection, or a certificate authority is missing |
| `OutOfMemoryError` | Too little memory for its work |
| Errors for one target only | Password, port or the target itself |

More detail: parameter `mid.log.level` of the MID Server. It fills the disk quickly, so set it back afterward. The older parameters `debug` and `debug.logging` are deprecated.

## An overview by script

Only reads. *System Definition > Scripts - Background*, role `admin`. `setStrictQuery(true)` matters: without it, a wrong field name is ignored and **the number is wrong**.

```javascript
(function () {
    gs.getSession().setStrictQuery(true);   // wrong field names return nothing, not everything
    function count(table, query) {
        var ga = new GlideAggregate(table);
        if (!ga.isValid()) { return 'UNKNOWN (no such table)'; }
        ga.addEncodedQuery(query);
        ga.addAggregate('COUNT');
        ga.query();
        return ga.next() ? ga.getAggregate('COUNT') : 'UNKNOWN';
    }
    var day = '^sys_created_on>=javascript:gs.hoursAgoStart(24)';
    gs.info('Build: ' + gs.getProperty('glide.buildtag'));
    gs.info('MID Servers in total: ' + count('ecc_agent', 'sys_idISNOTEMPTY'));
    gs.info('MID Servers not Up: ' + count('ecc_agent', 'status!=Up'));
    gs.info('ECC errors, 24 h: ' + count('ecc_queue', 'state=error' + day));
    gs.info('Emails failed, 24 h: ' + count('sys_email', 'type=send-failed' + day));
    gs.getSession().setStrictQuery(false);  // the default
}());
```

If your instance has `glide.invalid_query.returns_no_rows` = `true`, leave out the last line. A 0 is only good news if the total is right too. **This script wasn't run on a real instance.** Never put scripts from the internet into *Scripts - Background* without understanding each line: they run with full access.

## Is it solved?

- [ ] The same action is as fast as on a normal day, measured in the transaction log
- [ ] No new errors of this kind for an hour, and at the time of the next busy period
- [ ] Session debug, log level and temporary accounts are back to normal

Not found? [Escalation](../escalation/index.md).

## Sources

- [Transaction logs](https://www.servicenow.com/docs/r/platform-administration/platform-performance/c_TransactionLogResponseTimes.html)
- [Slow queries](https://www.servicenow.com/docs/r/platform-administration/platform-performance/t_UseASlowQueryLog.html)
- [Resolving slow queries](https://www.servicenow.com/docs/r/platform-administration/platform-performance/resolving-slow-queries.html)
- [Active transactions](https://www.servicenow.com/docs/r/platform-administration/platform-performance/t_ViewAndKillAnActiveTransaction.html)
- [Debugging access rules](https://www.servicenow.com/docs/r/platform-security/access-control/c_AccessControlRulesDebug.html)
- [Stats Tools](https://www.servicenow.com/docs/r/platform-administration/c_StatsToolsDiagnosticsPlugin.html)
- [Resolving MID Server issues](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/r_MIDServerTroubleshooting.html)

## See also

- [ServiceNow — Common Issues](../common-issues/index.md)
- [ServiceNow — Health Checks](../../operations/health-checks/index.md)
