---
description: "Aria Operations for Logs diagnostics: System Monitor, hosts, agents, configuration files and support bundles, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Operations for Logs — Diagnostics

<div class="kb-summary">
Diagnostic tools in VMware Aria Operations for Logs 8.18: the System Monitor, the Hosts and Agents pages, the appliance's own log files, and support bundles from the web interface, the command line or the API.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    A["System Monitor"] --> B["Hosts and Agents"] --> C["Configuration<br/>and log files"] --> D["Support bundle"]
```

## Steps

1. **Management > System Monitor**: resources, active queries and statistics for each node.
2. **Management > Hosts** and **Management > Agents**: which sources and agents have stopped sending.
3. The active configuration is the highest-numbered `/storage/core/loginsight/config/loginsight-config.xml#<n>`.
4. Make a support bundle if Broadcom Support asks:
   - Web interface: **Management > Cluster**, **Download Support Bundle** (streamed, no space used on the node)
   - Command line: `loginsight-support-bundle` (written to `/storage/var/`)
   - API: `POST appliance/vm-support-bundle`

Delete old bundles from `/storage/var/` when the case is closed.

## Verify resolution

- The cause is found and fixed, and health checks pass

---

## See also

- [Aria Operations for Logs — Common Issues](../common-issues/)
- [Aria Ops for Logs — Escalation](../escalation/)
