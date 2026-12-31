---
tags:
  - certifications
description: "Storage certification review plan: eight weeks to the NetApp ONTAP administrator exam NCDA, with a lab and a checklist."
---
# Storage Certification Review Plan

<div class="kb-summary">
Eight weeks to the NetApp exam NCDA. The plan works for other vendors too.

*Applies to: Storage certifications, checked on 2026-12-31*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
g: "1. Exam topics\nfrom the vendor"
l: "2. One topic\nper week"
h: "3. Do it in a lab"
p: "4. Practice questions"
b: "5. Check the code,\nthen book"
g -> l -> h -> p
p -> l: "weak topic"
p -> b
```

## Eight weeks

| Week | Learn | You can do |
|---|---|---|
| 1 | Cluster, nodes, aggregates, SVMs, volumes | Create an SVM and a volume |
| 2 | Network: LIFs, failover, DNS | Move a LIF to another node |
| 3 | NFS and SMB | Share one folder with both |
| 4 | iSCSI, FC, NVMe | Give a LUN to a host with two paths |
| 5 | Snapshots, SnapMirror | Restore a file, fail over to the copy |
| 6 | Dedupe, compression, FabricPool | Read the savings of a volume |
| 7 | Security, performance, upgrades | Find the busiest volume |
| 8 | Practice questions | Explain every wrong answer |

## Where to practise

| What | Notes |
|---|---|
| ONTAP simulator | Runs in VMware. You need a NetApp support account |
| NetApp Lab on Demand | Ready labs in the browser. You need an account |
| Our pages | [ONTAP](../../../storage/products/netapp/ontap/index.md), [SnapMirror](../../../storage/products/netapp/snapmirror/index.md) |

**Never practise on a production system.** Commands for deleting volumes and breaking mirrors work at once.

## Another vendor

| Instead of | FlashArray | PowerStore |
|---|---|---|
| SVM and volume | Volume, host, host group | Volume, host, NAS server |
| SnapMirror | Async replication, ActiveDR, ActiveCluster | Async replication, Metro |
| Our pages | [FlashArray](../../../storage/products/pure/flasharray/index.md) | [PowerStore](../../../storage/products/dell/powerstore/index.md) |

Before you book:

- [ ] The exam code is on the vendor's own site
- [ ] The topics match the version of the system in your lab
- [ ] You can do weeks 1 to 7 without notes

Sources: [ONTAP documentation](https://docs.netapp.com/us-en/ontap/index.html).
