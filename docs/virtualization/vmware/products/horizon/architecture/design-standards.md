---
description: "Horizon 8 design standards: Connection Server and pod limits, n+1, resource blocks, UAG sizing, Cloud Pod Architecture and server sizing, from Omnissa's documentation."
tags:
  - architecture
  - horizon
  - vmware

---
# Horizon — Design Standards

<div class="kb-summary">
Design standards for Omnissa Horizon 8 from Omnissa's architecture guide: 4,000 sessions per Connection Server (2,000 when tunnelling), seven Connection Servers and 20,000 sessions per pod, one extra server for resilience, resource blocks per hypervisor manager, and Cloud Pod Architecture across pods.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Limits

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Check Omnissa's Configuration Maximums for current numbers.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_cs: "Connection Server:\n4,000 sessions"
n_p: "Pod: up to 7 CS,\n20,000 sessions"
n_b: "Resource blocks\n(vCenter each)"
n_cpa: "Cloud Pod Architecture:\nup to 250,000 sessions"
n_cs -> n_p
n_p -> n_b
n_p -> n_cpa
```

| Item | Limit or guidance |
|---|---|
| Sessions per Connection Server | 4,000; 2,000 when tunnelling through its Blast, PCoIP or HTTPS gateways |
| Connection Servers per pod | Up to 7, with up to 20,000 sessions per pod |
| Resilience | Deploy one more Connection Server than the load needs |
| Unified Access Gateway | Standard size about 2,000 sessions; extra large (2512 and later) up to 4,000 |
| Cloud Pod Architecture | Joins pods; up to 250,000 sessions |
| Hypervisor managers per pod | Up to 5 (for cloud capacity) |

## Connection Server Host

| Resource | Required | Recommended |
|---|---|---|
| CPU | Pentium IV 2.0 GHz or higher | 4 CPUs |
| Memory | 4 GB | At least 10 GB (for 50 or more desktops) |
| Network | 100 Mbps | 1 Gbps |

Use a dedicated machine with a static IP address and a supported Windows Server version (KB 78652). Keep replicated
Connection Servers in the same location on a fast LAN; use Cloud Pod Architecture across sites.

---

## See also

- [Horizon — How It Works](../how-it-works/)
- [Horizon — Deploy](../../deploy/)
