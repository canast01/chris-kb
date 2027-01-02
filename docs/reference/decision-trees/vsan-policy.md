---
tags:
  - vmware
  - vsan
  - decision-tree
description: "Choose a vSAN storage policy: how many failures it survives, RAID type, number of hosts and space needed, for OSA and ESA clusters."
---
# vSAN Storage Policy Decision Tree

<div class="kb-summary">
Which vSAN policy fits? It depends on the architecture, the number of hosts, and how many failures a VM must survive.

*Applies to: vSAN 8 and 9, OSA and ESA*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "ESA or OSA?" {shape: diamond}
e: "6 or more\nhosts?" {shape: diamond}
o: "6 or more hosts,\nall-flash?" {shape: diamond}
e6: "RAID-6\nsurvives 2"
e5: "RAID-5\nsurvives 1"
o6: "RAID-6\nsurvives 2"
o1: "RAID-1, or RAID-5\nfrom 4 hosts"
q -> e: "ESA"
q -> o: "OSA"
e -> e6: "yes"
e -> e5: "no"
o -> o6: "yes"
o -> o1: "no"
```

*Survives* is what vSphere calls **failures to tolerate** (FTT). Look up the architecture at the cluster: **Configure → vSAN → Services**.

## How Much Space, How Many Hosts?

| Survives | Type | Fewest hosts | 100 GB of data needs |
|---|---|---|---|
| 1 | RAID-1 (mirror) | 3 | 200 GB |
| 1 | RAID-5 on **OSA** (3+1) | 4 | 133 GB |
| 1 | RAID-5 on **ESA** (2+1) | 3 | 150 GB |
| 1 | RAID-5 on **ESA** (4+1) | 6 | 125 GB |
| 2 | RAID-6 (4+2) | 6 | 150 GB |
| 2 | RAID-1 | 5 | 300 GB |
| 3 | RAID-1 | 7 | 400 GB |

On ESA, vSAN chooses between 2+1 and 4+1 itself. In VCF 9.1 with *Auto-RAID*, RAID-5 is always 2+1 ([VMware](https://www.vmware.com/docs/vmw-vsan-space-efficiency)).

**Plan one host more than the table says.** Then vSAN can repair itself when a host fails.

## Rules

- **ESA:** RAID-5 and RAID-6 are as fast as a mirror. So there's hardly a reason for RAID-1
- **OSA:** RAID-5 and RAID-6 need all-flash. They cost more work for each write. For databases that write a lot, compare with RAID-1
- **Survives 0** is only for data that you can lose
- **A policy change rebuilds the data.** That needs free space and time. Try it with one VM, not with the default policy of the cluster
- **Encryption:** on OSA it works together with deduplication and compression. Turning it on later rewrites all the data
- **Deduplication on ESA** needs VCF 9.1. Version 8 has only compression there

## Sources

[RAID types and hosts](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/vsan-deployment-administration-and-monitoring/administering-vmware-vsan/increasing-space-efficiency-in-a-vsan-cluster/using-raid-5-6-erasure-coding-in-vsan-cluster.html), [vSAN questions and answers](https://www.vmware.com/docs/vmw-vsan-faqs).

## See also

- [Create and apply a policy](../../virtualization/vmware/products/vsan/operations/storage-policies.md)
- [vSAN capacity check](../../virtualization/vmware/operations/runbooks/vsan-capacity-check.md)
- [Decision trees](index.md)
