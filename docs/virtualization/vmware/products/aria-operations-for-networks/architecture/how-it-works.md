---
description: "How Aria Operations for Networks 6.14 works: collectors, pairing, data sources, flows and the platform, from Broadcom's documentation."
tags:
  - architecture
  - aria-networks
  - vmware

---
# Aria Operations for Networks — How It Works

<div class="kb-summary">
How Aria Operations for Networks 6.14 works: collector VMs are paired with the platform using a shared secret, poll configuration from data sources and receive NetFlow/IPFIX/sFlow flows; the platform correlates flows, VMs, firewall rules and applications for search, the network map and micro-segmentation planning.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Components

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Shared secret\nfrom platform UI"
n_c: "Collector VM"
n_p: "Platform"
n_f: "Flows: IPFIX,\nNetFlow, sFlow"
n_s -> n_c
n_c -> n_p: "paired"
n_f -> n_c
```

| Component | Role |
|---|---|
| Platform VM (one, or a cluster) | Processing, storage, web UI and REST API |
| Collector VM | Collects data from data sources and flows, sends it to the platform |
| Data source | vCenter, NSX, switches, routers, firewalls, load balancers, clouds, CMDBs, physical flow exporters |

## How Data Flows

1. You add data sources in **Settings > Accounts and Data Sources**, each assigned to a collector.
2. The collector polls their configuration and receives flows (for example IPFIX from vCenter or NSX).
3. The platform correlates flows with VMs, security groups and firewall rules, for search, the network map,
   applications and micro-segmentation recommendations.
4. Backups cover configuration only, not flows or application data.

---

## See also

- [Aria Operations for Networks — Design Standards](../design-standards/)
- [Aria Operations for Networks — Deploy](../../deploy/)
- [vRNI Integrations](../integrations/)
