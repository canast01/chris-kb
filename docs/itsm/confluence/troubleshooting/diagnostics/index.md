---
tags:
  - confluence
  - troubleshooting
  - diagnostics
description: "Collect Confluence logs, thread dumps, heap dumps, database facts and a support zip, without stopping Confluence or sharing secrets."
---
# Confluence — Diagnostics

<div class="kb-summary">
Collect the facts that explain a Confluence problem.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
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
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** root or the user of Confluence on the node, and system administrator
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

## Logs

These are in `<local_home>/logs/`:

| Log | Shows |
|---|---|
| `atlassian-confluence.log` | Most errors |
| `atlassian-confluence-security.log` | Sign-in, rights |
| `atlassian-confluence-index.log` | Search index |
| `atlassian-synchrony.log` | The editor |
| `atlassian-confluence-outgoing-mail.log` | Mail |
| `atlassian-confluence-health-checks.log` | Results of the health checks |

And in `<install>/logs/`: `catalina.out` (start, thread dumps), the access log (who asked for what, kept for 30 days) and the memory log.

Every node has its **own** logs. Look at all of them.

```bash
L=/var/atlassian/application-data/confluence/logs/atlassian-confluence.log
sudo grep -E ' (ERROR|FATAL) ' "$L" | tail -30
sudo grep -c 'OutOfMemoryError' "$L" /opt/atlassian/confluence/logs/catalina.out
```

Read the **first** error at the time when it began. Later ones are often only results. In a long Java error, look for the last `Caused by:`.

**More detail:** **General Configuration > Logging and Profiling**. It counts until the next restart. Set it back afterwards, because `DEBUG` writes a lot, and can write private data.

**Log analyzer** in *Troubleshooting and support tools* compares the log with problems that Atlassian knows.

Source: [logs](https://confluence.atlassian.com/doc/working-with-confluence-logs-108364721.html).

## Thread Dumps

They show what Confluence is doing. Atlassian wants **six, ten seconds apart, while the problem happens**. Confluence goes on running.

**On the web page:** *Troubleshooting and support tools > Create support zip*, with **runtime diagnostics data**.

**If the web page doesn't answer:**

```bash
ps -eo pid,user,args | grep '[c]atalina'        # exactly one Confluence? Take its number and user
PID=<number>
CUSER=<user>
D=/var/tmp/confluence-dumps; sudo install -d -m 700 -o "$CUSER" "$D"
for i in 1 2 3 4 5 6; do
  sudo -u "$CUSER" top -b -H -n 1 -p "$PID" | sudo tee "$D/cpu-$i.txt" > /dev/null
  sudo -u "$CUSER" <java_home>/bin/jstack -l "$PID" | sudo tee "$D/threads-$i.txt" > /dev/null
  sleep 10
done
```

No `jstack`? The Java that comes with Confluence may not have it. Then use `sudo kill -3 "$PID"`: it doesn't stop Confluence, and writes the dump into `catalina.out`.

- The same thread is in the same place in all six: it hangs there
- Many threads say `BLOCKED`: look who holds the lock
- Many wait for the database: look there next

Source: [thread dumps](https://confluence.atlassian.com/doc/generating-a-thread-dump-188095.html).

## Heap Dump

Only for memory problems, and if support asks.

!!! danger "It stops Confluence, and it contains secrets"
    Confluence stands still while it's written, for some minutes with a big memory. The file is as big as the used memory, and holds passwords, tokens and page text. Take the node out of the load balancer first.

```bash
df -h /var/tmp                                   # more free space than Confluence's memory?
sudo -u "$CUSER" <java_home>/bin/jmap -dump:format=b,file=/var/tmp/confluence-dumps/heap.bin "$PID"
```

Atlassian prefers that Confluence writes it by itself when memory runs out. Add to `setenv.sh`: `-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=<folder>`. The folder needs enough space.

## Database

```sql
-- PostgreSQL, only reads: what has been running for longer than a minute?
SELECT pid, now() - query_start AS runs_for, state, wait_event_type, left(query, 100) AS query
FROM pg_stat_activity
WHERE datname = 'confluence' AND state <> 'idle' AND now() - query_start > interval '1 minute'
ORDER BY runs_for DESC;

-- Who waits for whom?
SELECT pid, pg_blocking_pids(pid) AS blocked_by, left(query, 80) AS query
FROM pg_stat_activity WHERE cardinality(pg_blocking_pids(pid)) > 0;
```

Send the result to the database admin **before** anyone ends a session.

## Editor and Proxy

In Chrome: open the developer tools, **Network > WS**, and edit a page. You must see a WebSocket connection with status 101. If there's none, the proxy doesn't let it through. The editor then uses a slower way.

## Cluster

```bash
nc -zv <other_node> 5801
timedatectl | grep -i sync
mount | grep <shared_home>
```

**General Configuration > Clustering** shows each node with its load and memory.

## Support Zip

**General Configuration > Troubleshooting and support tools > Create support zip.** In a cluster, choose the node that has the problem.

!!! warning "Look inside before you send it"
    It can contain names, addresses and more. See [Escalation](../escalation/index.md#check-for-secrets).

## Verify

You have enough when you can say:

- When did it start, and what changed before?
- Who is affected: one person, one node, everyone?
- What is the **first** error?

Afterwards, set the logs back to normal, and delete dumps that nobody needs any more. They contain secrets.

## See also

- [Common Issues](../common-issues/index.md)
- [Escalation](../escalation/index.md)
