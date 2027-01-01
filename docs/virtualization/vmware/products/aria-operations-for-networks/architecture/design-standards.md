---
description: "Aria Operations for Networks 6.14 sizing: platform and collector brick sizes, clusters and reservations, from Broadcom's documentation."
tags:
  - architecture
  - aria-networks
  - vmware

---
# Aria Operations for Networks — Design Standards

<div class="kb-summary">
Sizing Aria Operations for Networks 6.14 from Broadcom's guide: platform bricks (Medium, Large, Extra Large) or a 3–15 node Extra Large cluster, collector bricks (Medium to 2X Large), 100% CPU and RAM reservations, and network latency under 500 ms to the upgrade server.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Platform Bricks

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_m: "Medium"
n_l: "Large"
n_xl: "Extra Large"
n_cl: "Extra Large\ncluster, 3-15 nodes"
n_m -> n_l
n_l -> n_xl
n_xl -> n_cl
```

| Platform brick | RAM | Disk |
|---|---|---|
| Medium | 32 GB | 1 TB |
| Large | 48 GB | 1 TB |
| Extra Large | 64 GB | 2 TB |

Core counts depend on the CPU generation; see the guide's table. Some features (for example 170K-flow scale) need
Extra Large. Larger deployments use a cluster of Extra Large platform nodes.

## Collector Bricks

| Collector brick | RAM | Disk |
|---|---|---|
| Medium | 12 GB | 200 GB |
| Large | 16 GB | 200 GB |
| Extra Large | 24 GB | 200 GB |
| 2X Large | 48 GB | 300 GB |

## Rules

- Reserve 100% of the CPU and RAM for every node.
- Keep latency between the platform and the upgrade server under 500 ms.
- Supported TLS versions: 1.2 and 1.3.

---

## See also

- [Aria Operations for Networks — How It Works](../how-it-works/)
- [Aria Operations for Networks — Deploy](../../deploy/)
