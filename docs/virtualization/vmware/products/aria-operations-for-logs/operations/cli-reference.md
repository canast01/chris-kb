---
description: "Aria Operations for Logs commands: service loginsight restart, shutdown -h now, loginsight-support-bundle and li-reset-admin-passwd.sh, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - operations
  - vmware
---
# Aria Operations for Logs — CLI Reference

<div class="kb-summary">
The few shell commands Broadcom's Aria Operations for Logs 8.18 guide documents on the appliance: restarting the service, powering off, creating a support bundle and resetting the admin password. Most administration is in the web interface or the REST API.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Run these as root over SSH (port 22; SSH stays off until the root password is set). Earlier versions of this
page showed a command-line tool and API calls that aren't in Broadcom's guide; they've been removed.

```mermaid
flowchart LR
    W["Web interface<br/>(most tasks)"] --> L["Aria Operations<br/>for Logs"]
    S["SSH as root<br/>(few commands)"] --> L
    A["REST API<br/>(/rest-api reference)"] --> L
```

## Commands in Broadcom's Guide

```text
service loginsight restart
shutdown -h now
loginsight-support-bundle
li-reset-admin-passwd.sh
```

| Command | What it does |
|---|---|
| `service loginsight restart` | Restarts the service; closes user sessions. The web interface (Management > Cluster) is the usual way |
| `shutdown -h now` | Powers off the node safely |
| `loginsight-support-bundle` | Creates a support bundle in `/storage/var/` |
| `li-reset-admin-passwd.sh` | Resets the admin password and shows the new one; use only when no admin can sign in |

## REST API

Each appliance serves its API reference at `https://<host>/rest-api`. API sessions start with a POST to `/api/v2/sessions`
on port 9543, as Broadcom's KB 430882 shows.

---

## See also

- [Aria Ops for Logs — Procedures](../procedures/)
- [Aria Operations for Logs — Scripts Reference](../scripts/)
- [Aria Operations for Logs — Health Checks](../health-checks/)
