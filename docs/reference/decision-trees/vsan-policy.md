---
tags:
  - vsan
  - storage
  - architecture
description: "Choose the right vSAN storage policy: FTT level, RAID type (mirror vs erasure coding), encryption, and dedup/compression based on cluster size and requirements."
---
# vSAN Storage Policy Decision Tree

*Applies to: All products*

<div class="kb-summary">
Choose the right vSAN storage policy: FTT level, RAID type (mirror vs erasure coding), encryption, and dedup/compression based on cluster size and requirements.
</div>

```d2
direction: down

q: "How many failures\nmust it survive?" {shape: diamond}
a: "Architecture?" {shape: diamond}
e: "RAID-5\n3 or more hosts" {shape: rectangle}
o: "4 or more hosts,\nall-flash?" {shape: diamond}
r5: "RAID-5\n1.33x space" {shape: rectangle}
r1: "RAID-1\n3 or more hosts, 2x space" {shape: rectangle}
b: "6 or more hosts,\nall-flash?" {shape: diamond}
r6: "RAID-6\n1.5x space" {shape: rectangle}
m2: "RAID-1\n5 or more hosts, 3x space" {shape: rectangle}
m3: "RAID-1\n7 or more hosts, 4x space" {shape: rectangle}

q -> a: "1"
q -> b: "2"
q -> m3: "3"
a -> e: "ESA"
a -> o: "OSA"
o -> r5: "Yes"
o -> r1: "No"
b -> r6: "Yes"
b -> m2: "No"
```

## Quick reference

| FTT | RAID | Min hosts | Overhead | Use case |
|---|---|---|---|---|
| 1 | RAID-1 Mirror | 3 | 2× | Small clusters, dev/test |
| 1 | RAID-5 EC (OSA) | 4 | 1.33× | Production, ≥4 nodes, all-flash |
| 1 | RAID-5 EC (ESA) | 3 | 1.5× (2+1), or 1.25× (4+1) with 6 or more hosts | Production |
| 2 | RAID-1 Mirror | 5 | 3× | Critical workloads, small cluster |
| 2 | RAID-6 EC | 6 | 1.5× | Production, best efficiency |
| 3 | RAID-1 Mirror | 7 | 4× | Mission-critical only |

## Key rules

- **FTT=1 + RAID-5** needs at least 4 hosts on OSA (3 data + 1 parity). ESA can use 2 data + 1 parity, which needs at least 3 hosts.
- **FTT=2 + RAID-6** needs at least 6 hosts (4 data + 2 parity).
- **Data-at-rest encryption** on vSAN OSA **works with deduplication and compression**. vSAN deduplicates and compresses the data first, then encrypts it. See [vSAN Data-At-Rest Encryption](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/vsan-deployment-administration-and-monitoring/administering-vmware-vsan/using-encryption-in-a-vsan-cluster-1/vsan-data-at-rest-encryption.html).
- **vSAN ESA** 8.x has compression but no deduplication. Global deduplication is generally available from VCF 9.1, where it also works with data-at-rest encryption.
- Policies are applied per-VM or per-VMDK via SPBM in vCenter → Policies and Profiles.

## See also

- [vSAN Cheat Sheet](../../cheat-sheets/vsan/)
- [vSAN Architecture](../../../virtualization/vmware/products/vsan/architecture/)
- [vSAN Operations](../../../virtualization/vmware/products/vsan/operations/procedures/)
- [Back to Decision Trees](index.md)
