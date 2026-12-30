---
tags:
  - jira
  - operations
  - health-checks
search:
  boost: 1.5
description: "Check Jira Data Center each day and week: status page, cluster nodes, search index, disk, database, backups and logs."
---
# Jira — Health Checks

<div class="kb-summary">
Quick checks that show whether Jira is healthy.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
a: "Status"
b: "Nodes"
c: "Index"
d: "Disk and\ndatabase"
e: "Backup"
f: "Log"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a system admin token for the API, and a login on the nodes
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

## Run This Routine

**1. Everything that the API can tell.** The script is on the [Scripts](../scripts/index.md#check-jira) page.

```bash
JIRA_URL=https://jira.example.com JIRA_TOKEN_FILE=~/.jira-token ./check-jira.sh
```

```text title="Example"
OK       Jira says RUNNING
OK       node n1 ACTIVE
OK       node n2 ACTIVE
OK       index on n1 has 10072 of 10072 issues
```

**2. On each node:**

```bash
df -h /var/atlassian /opt/atlassian <shared_home>      # space
df -i /var/atlassian <shared_home>                     # number of files
free -h
sudo grep -E ' (ERROR|FATAL) ' /var/atlassian/application-data/jira/log/atlassian-jira.log | tail -20
```

**3. Database** (it asks for the password):

```bash
psql -h <database> -U jira -d jiradb -c "SELECT state, count(*) FROM pg_stat_activity WHERE datname = 'jiradb' GROUP BY state;"
psql -h <database> -U jira -d jiradb -c "SELECT pg_size_pretty(pg_database_size('jiradb'));"
```

**4. Backup:**

```bash
ls -lht /backup/jira | head -4       # from last night?
```

## What the Results Mean

The numbers are **our starting points**, not limits from Atlassian. Learn what's normal for your site.

| Check | Good | Do something |
|---|---|---|
| Status | `RUNNING` | `MAINTENANCE`: an upgrade or index build runs, or something is wrong. `ERROR`: read the log. `STARTING`: wait |
| Node | ACTIVE | *No heartbeat*: see [Common Issues](../../troubleshooting/common-issues/index.md#a-node-is-missing) |
| Index | Close to the number of tickets | More than a few are missing: see [Common Issues](../../troubleshooting/common-issues/index.md#search-shows-too-little) |
| Disk | Under 80% | A full disk can damage the index |
| Database connections | Far below `pool-max-size` × nodes | Look for slow queries first. Don't just make the number bigger |
| `idle in transaction` | 0, or gone after seconds | If it stays, find out which app does it |
| Log | No **new** kind of error | Compare with last week |

## Point the Load Balancer at `/status`

`/status` needs no sign-in. Use it as the health check. It says `RUNNING` with code 200.

Let your monitoring also **sign in and open a ticket**. Jira can say `RUNNING` while people can't work.

## Each Week

| What | Where |
|---|---|
| Jira's own checks | **System > Troubleshooting and support tools** |
| Nodes | **System > Clustering** |
| Space for attachments | How much did it grow? |
| Mails that wait | **System > Mail queue** |
| Security news | [Atlassian's bulletins](https://www.atlassian.com/trust/security/advisories) |

## Each Month

- End dates: license, web certificate, sign-in certificate, tokens for scripts
- Apps with updates, and apps that nobody uses
- [People who shouldn't have access](../../security/access-control/index.md#check-the-rights)
- Every three months: [test a restore](../backup-restore/index.md#test-the-backup)

## See also

- [Scripts](../scripts/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
- [Diagnostics](../../troubleshooting/diagnostics/index.md)
