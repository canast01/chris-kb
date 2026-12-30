---
tags:
  - jira
  - troubleshooting
  - diagnostics
description: "Collect Jira logs, thread dumps, heap dumps, database facts and a support zip, without stopping Jira or sharing secrets."
---
# Jira — Diagnostics

<div class="kb-summary">
Collect the facts that explain a Jira problem.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
a: "Time and\nsymptom"
b: "Logs"
c: "Thread dumps"
d: "Database"
e: "Support zip"
a -> b
b -> c
c -> d
d -> e
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** root or the `jira` user on the node, and system admin
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

## Logs

| Log | Where | Shows |
|---|---|---|
| Jira | `<local_home>/log/atlassian-jira.log` | Most errors |
| Start and Tomcat | `<install>/logs/catalina.out` | Start problems, thread dumps |
| Requests | `<install>/logs/access_log.<date>` | Who asked for what, and how long it took |
| Memory | `<install>/logs/*gc*` | Long pauses |
| Audit | `<local_home>/log/audit/` | Who changed what |

Every node has its **own** logs. Look at all of them.

```bash
L=/var/atlassian/application-data/jira/log/atlassian-jira.log
sudo grep -E ' (ERROR|FATAL) ' "$L" | tail -30
sudo grep -c 'OutOfMemoryError' "$L" /opt/atlassian/jira/logs/catalina.out
```

Read the **first** error at the time when it began. Later ones are often only results. In a long Java error, look for the last `Caused by:`.

**More detail:** **System > Logging and profiling**. It counts until the next restart, on this node only. Set it back afterwards.

!!! warning "DEBUG can write passwords to the log"
    Atlassian says so. Use it only for one part and a short time, and protect the file.

## Thread Dumps

They show what Jira is doing. Take six, ten seconds apart, **while the problem happens**. Jira goes on running.

```bash
pgrep -u jira -af java         # exactly one Jira? Then take its number
PID=<number>
D=/var/tmp/jira-dumps; sudo install -d -m 700 -o jira "$D"
for i in 1 2 3 4 5 6; do
  sudo -u jira top -b -H -n 1 -p "$PID" | sudo tee "$D/cpu-$i.txt" > /dev/null
  sudo -u jira <java_home>/bin/jstack -l "$PID" | sudo tee "$D/threads-$i.txt" > /dev/null
  sleep 10
done
```

- The same thread is in the same place in all six: it hangs there
- Many threads say `BLOCKED`: look who holds the lock
- Many wait for the database: look there next
- To find a busy thread: change its number from `top` to hexadecimal (`printf '0x%x\n' <number>`), and look for `nid=` with this value

## Heap Dump

Only for memory problems, and if support asks.

!!! danger "It stops Jira, and it contains secrets"
    Jira stands still while it's written, for some minutes with a big memory. The file is as big as the used memory, and holds passwords, tokens and ticket text. Take the node out of the load balancer first.

```bash
df -h /var/tmp                                   # more free space than Jira's memory?
sudo -u jira <java_home>/bin/jcmd "$PID" GC.heap_dump /var/tmp/jira-dumps/heap.hprof
```

Jira can also write one by itself when memory runs out: `-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=<folder>` in `setenv.sh`. The folder needs enough space.

## Database

```sql
-- PostgreSQL, only reads: what has been running for longer than a minute?
SELECT pid, now() - query_start AS runs_for, state, wait_event_type, left(query, 100) AS query
FROM pg_stat_activity
WHERE datname = 'jiradb' AND state <> 'idle' AND now() - query_start > interval '1 minute'
ORDER BY runs_for DESC;

-- Who waits for whom?
SELECT pid, pg_blocking_pids(pid) AS blocked_by, left(query, 80) AS query
FROM pg_stat_activity WHERE cardinality(pg_blocking_pids(pid)) > 0;
```

Send the result to the database admin **before** anyone ends a session.

## Requests

The fields in the access log depend on your `server.xml`. Look at one line first. In many versions, the person is field 3:

```bash
sudo head -1 /opt/atlassian/jira/logs/access_log.<date>
sudo awk '/\/rest\// {print $3}' /opt/atlassian/jira/logs/access_log.<date> | sort | uniq -c | sort -rn | head
```

## Cluster

```bash
nc -zv <other_node> 40001 && nc -zv <other_node> 40011
timedatectl | grep -i sync
mount | grep <shared_home>
```

Then **System > Clustering**, or [the API](../../operations/cli-reference/index.md#admin-data-center).

## Support Zip

**System > Troubleshooting and support tools > Create support zip.** Do it on the node with the problem, and soon, because logs roll over.

Jira removes passwords from the **settings** in it, but **not names and text from the logs**. [Look inside before you send it](../escalation/index.md#check-for-secrets).

## Verify

- You can say in one sentence: *since when, for whom, what the first error is, and what changed*
- Log levels are back to normal
- Dumps are deleted when the case is closed

## See also

- [Common Issues](../common-issues/index.md)
- [Escalation](../escalation/index.md)
- [Health Checks](../../operations/health-checks/index.md)
