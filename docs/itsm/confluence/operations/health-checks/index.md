---
tags:
  - confluence
  - operations
description: "Check Confluence Data Center each day and week: status, nodes, search index, Synchrony, disk, database, backups, certificates and versions."
---
# Confluence — Health Checks

<div class="kb-summary">
What to check each day, each week and each month.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
a: "Each day\n5 minutes"
b: "Each week\n20 minutes"
c: "Each month\n1 hour"
a -> b
b -> c
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a Confluence administrator, and a login on the servers
- **Changes:** nothing. All checks only read
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

## Run This Routine

```bash
CONF_URL=https://confluence.example.com CONF_TOKEN_FILE=~/.conf-token EXPECTED_NODES=2 ./check-confluence.sh
```

The script is in [Scripts](../scripts/index.md#check-confluence). Then, on each node:

```bash
df -h /var/atlassian/application-data/confluence /data/confluence/shared
grep -cE ' (ERROR|FATAL) ' /var/atlassian/application-data/confluence/logs/atlassian-confluence.log
free -h
```

And on the backup server:

```bash
ls -ltd /backup/confluence/*/ | head -3
```

## Each Day

| Check | Good | If not |
|---|---|---|
| `/status` | `RUNNING` | [Not starting](../../troubleshooting/common-issues/index.md#confluence-doesnt-start) |
| Nodes | All are there | [Lost node](../../troubleshooting/common-issues/index.md#a-node-is-missing) |
| Free disk | Enough for some weeks | Look at `attachments/`, `logs/` and `backups/` |
| Errors in the log | About as many as yesterday | Read the new ones |
| Backup | A new folder from last night, without `.partial` | Repair it **today** |

Write down normal numbers for **your** site. Then you see a change quickly. The old page had fixed limits for heap, disk and speed. We found no source for them.

## Each Week

| Check | Where |
|---|---|
| Red or yellow lines | **Troubleshooting and support tools > Instance health** |
| Search is up to date | **Content Indexing**: the queues get shorter, not longer |
| Editing together | **Collaborative editing**: Synchrony is running |
| Mail | **Mail Queue**, and the error queue |
| Jobs | **Scheduled Jobs**: did they run? |
| Security warnings | `https://confluence.example.com/plugins/servlet/lighthouse` |

## Each Month

- **Updates:** compare your version with [Release Notes](../../release-notes.md#security-fixes)
- **Apps:** update them. Remove the ones that nobody uses
- **Administrators:** is each person in `confluence-administrators` still right?
- **Open spaces:** run [open-spaces.sh](../scripts/index.md#open-spaces)
- **Licenses:** how many people can you still add?

    ```bash
    api "$CONF_URL/rest/license/1.0/license/remainingSeats"
    ```

    First define `api` as in [CLI Reference](../cli-reference/index.md#sign-in-without-showing-the-token)

- **Certificate:** how long is it still valid?

    ```bash
    echo | openssl s_client -connect confluence.example.com:443 -servername confluence.example.com 2>/dev/null | openssl x509 -noout -enddate
    ```

- **Growth:** pages, spaces and database size. Compare with [the size limits](../../architecture/design-standards/index.md#size-limits-to-know)

Every three months: [test a restore](../backup-restore/index.md#verify).

## Verify

Your monitoring should send an alert for at least these:

- `/status` isn't `RUNNING`, or a node is missing
- No new backup for 26 hours
- Disk is nearly full
- The certificate ends in less than 30 days

Test each alert once. An alert that never came may be broken.

## See also

- [Scripts](../scripts/index.md)
- [Diagnostics](../../troubleshooting/diagnostics/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
