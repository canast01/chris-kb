---
description: "Aria Operations for Logs design standards: Small, Medium and Large presets, 3 to 18 node clusters, Layer 2 placement and the integrated load balancer, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-logs
  - vmware

---
# Aria Operations for Logs — Design Standards

<div class="kb-summary">
Sizing and design rules for VMware Aria Operations for Logs 8.18 from Broadcom's documentation: preset appliance sizes by ingest rate, cluster minimums and limits, Layer 2 placement, and using the integrated load balancer even with one node.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Sizing Presets

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    A{"Daily log volume?"} -->|"up to 30 GB"| S["Small<br/>(test only)"]
    A -->|"up to 75 GB"| M["Medium"]
    A -->|"up to 225 GB"| L["Large"]
    A -->|"more"| C["Cluster of<br/>Medium or Large"]
```

| Preset | Ingest rate | vCPU | Memory | IOPS | Syslog connections | Events per second |
|---|---|---|---|---|---|---|
| Small | 30 GB/day | 4 | 8 GB | 500 | 100 | 2,000 |
| Medium | 75 GB/day | 8 | 16 GB | 1,000 | 250 | 5,000 |
| Large | 225 GB/day | 16 | 32 GB | 1,500 | 750 | 15,000 |

Small is for proofs of concept and tests only; the minimum disk is 530 GB. Broadcom's KB 80928 covers larger sizes and
KB 344251 a sizing calculator.

## Cluster Rules

- At least 3 nodes, up to 18; use Medium or larger for every node. An 18-node cluster ingests 270,000 events per second
  (about 4 TB a day).
- All nodes on the same Layer 2 network. WAN or geo-clustering isn't supported.
- Use the integrated load balancer in every deployment, including single nodes, and point clients at an FQDN for its
  address.
- A syslog aggregator can add connections, but not events per second. Aria Operations for Logs can't itself act as one.

---

## See also

- [Aria Operations for Logs — How It Works](../how-it-works/)
- [Aria Operations for Logs — Deploy](../../deploy/)
