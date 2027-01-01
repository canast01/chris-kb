---
tags:
  - reference
  - vmware
  - aria
description: "The shell commands and first API call of Aria Operations for Logs, from Broadcom's guide."
---
# Aria Operations for Logs Cheat Sheet

<div class="kb-summary">
The few commands on the appliance, and how to start with the API. Most work is in the web interface.

*Applies to: VMware Aria Operations for Logs 8.18*
</div>

## On the appliance

Sign in over SSH as root.

| Command | What it does |
|---|---|
| `loginsight-support-bundle` | Makes a support bundle in `/storage/var/` |
| `service loginsight restart` | Restarts the service. **Everyone is signed out** |
| `li-reset-admin-passwd.sh` | Sets a new admin password and shows it. Only when no administrator can sign in |
| `shutdown -h now` | Turns off the node |

## In the web interface

| Task | Where |
|---|---|
| State of the nodes, restart | **Management > Cluster** |
| Search | **Explore Logs** |

## API

| Item | Value |
|---|---|
| Sign in | `POST /api/v2/sessions` on port 9543 |
| All calls | `https://<host>/rest-api` on your own appliance |

!!! tip "No logs from a host?"
    Test the way first: can the host reach the appliance on port 514 (syslog), or port 1514 for syslog with TLS? The [health checks](../../virtualization/vmware/products/aria-operations-for-logs/operations/health-checks.md) have the steps.

## See also

- [Command reference](../../virtualization/vmware/products/aria-operations-for-logs/operations/cli-reference.md)
- [Procedures](../../virtualization/vmware/products/aria-operations-for-logs/operations/procedures.md)
- [Scripts](../../virtualization/vmware/products/aria-operations-for-logs/operations/scripts.md)
