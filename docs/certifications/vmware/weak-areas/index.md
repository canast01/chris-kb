---
tags:
  - certifications
  - vmware
description: "VMware certification weak areas: HA, DRS and FT, vSAN ESA and OSA, Tier-0 and Tier-1, reservations and limits, snapshots and backups."
---
# VMware Weak Areas

<div class="kb-summary">
Pairs that look the same in a question, and how to tell them apart.

*Applies to: VMware certifications for VCF and vSphere Foundation 9.0, checked on 2026-12-31*
</div>

## HA, DRS, FT, vMotion

| | Does | The VM stops |
|---|---|---|
| vMotion | Moves a running VM | No |
| DRS | Decides where VMs run, uses vMotion | No |
| HA | Starts VMs again after a host failed | **Yes, it restarts** |
| FT | Runs a second copy all the time | No |

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
h: "A host fails"
q: "Does the VM\nhave FT?"
f: "The copy takes over,\nno break"
r: "HA starts it\non another host"
h -> q
q -> f: "yes"
q -> r: "no"
```

## vSAN ESA or OSA

| | ESA | OSA |
|---|---|---|
| Disks | NVMe only | SSD, or SSD with hard disks |
| Built from | One storage pool per host | Disk groups with a cache disk |
| If one disk fails | Only that disk is lost | The whole group, if it was the cache disk |

## Standard or distributed switch

- **Standard switch:** you set it up on each host.
- **Distributed switch:** you set it up once in vCenter. Needed for Network I/O Control and for NSX.
- If vCenter is down, **VMs keep their network** on both.

## Tier-0 or Tier-1 in NSX

- **Tier-0** talks to your physical routers, mostly with BGP.
- **Tier-1** connects the segments of one team and hangs below a Tier-0.
- The **distributed firewall** works at each VM, the **gateway firewall** at the edge.

## Reservation, limit, shares

| | Means | When it counts |
|---|---|---|
| Reservation | Always guaranteed | Always. The VM doesn't start without it |
| Limit | Never more than this | Always, even if the host is empty |
| Shares | Who goes first | Only when there isn't enough |

## CPU ready

`%RDY` in `esxtop` is the share of time in which a VM **waited** for a processor. Above 5% per vCPU, look closer. **More vCPUs make it worse.**

## Snapshot or backup

A snapshot needs the original disk, so it is **not a backup**. Delete it after a few days: it grows and slows the VM.

## My weak areas

| Topic | What I got wrong | Right answer |
|---|---|---|
| | | |

Sources: [VCF 9.0 documentation](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0.html).

## See also

- [vSphere 8 topics](../vcp-dcv/index.md)
- [Cluster services](../../../virtualization/vmware/internals/cluster-services/index.md)
