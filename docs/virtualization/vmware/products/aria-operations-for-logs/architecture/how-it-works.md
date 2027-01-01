---
description: "How Aria Operations for Logs works: ingestion, index partitions, retention, NFS archiving, the integrated load balancer and content packs, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-logs
  - vmware

---
# Aria Operations for Logs — How It Works

<div class="kb-summary">
How VMware Aria Operations for Logs handles a log event: it arrives over syslog or the Ingestion API, is indexed into a partition with its own retention period, can be archived to NFS, and is searched, charted and alerted on. When free disk space drops below 3 percent, the oldest data is retired.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Ingestion

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system.

Sources send events over syslog (514 UDP/TCP, or 1514/6514 with TLS) or the Ingestion API (9000, or 9543 with TLS).
Windows and Linux agents use the API. Clients should send to the integrated load balancer (ILB) address, which spreads
traffic across the nodes and keeps accepting it if a node fails.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Event arrives\n(syslog or API)"
n_b: "Index partition\n(filter + retention)"
n_c: "Search, dashboards,\nalerts"
n_d: "NFS archive"
n_a -> n_b
n_b -> n_c
n_b -> n_d: "after retention,\nif archiving is on"
```

## Retention and Archiving

Index partitions let different kinds of log keep different retention periods. With archiving on, a partition's data is
copied to an NFS mount (NFS v3 or v4, no authentication, read and write for guest accounts). Every minute the appliance
checks free space; below 3 percent it retires the oldest data buckets.

## Using the Data

Searches, the Explore Logs chart, dashboards, content packs, alerts (email, webhook or Aria Operations) and scheduled
reports work on the indexed events.

---

## See also

- [Aria Ops for Logs — Standards](../design-standards/)
- [Aria Operations for Logs — Deploy](../../deploy/)
- [Aria Ops for Logs — Integrations](../integrations/)
