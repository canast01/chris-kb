---
tags:
  - capacity-planning
  - architecture
  - vmware
  - storage
description: "Capacity planning with worked examples: processor cores, memory, vSAN and array space, snapshots, and network, and when to order more."
---
# Capacity Planning Reference

<div class="kb-summary">
How many cores, how much memory and space do you need? Formulas with numbers worked out.

*Applies to: any vendor · vSAN 8.0 U3 and 9.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Measure the\nbusy weeks"
b: "Add growth\nfor 3 years"
c: "Add one spare\nhost"
e: "Order before\nit's 70% full"
a -> b -> c -> e
```

!!! danger "Did you use this page before?"
    **The old processor example was badly wrong.** It said 8 hosts for a load that needs more than 50. It divided by the cores of a processor, and then called the result "cores". If you ordered hosts with it, work it out again.

## Processor Cores

`cores = all vCPUs × how busy they are ÷ how busy the hosts may be`

| Step | Example |
|---|---|
| All vCPUs | 1,000 |
| Busy, at the busiest time | 20% |
| That is | 200 cores of work |
| Hosts may be busy up to | 65% |
| **Cores needed:** 200 ÷ 0.65 | **308** |
| Hosts with 32 cores: 308 ÷ 32 | 10 |
| One spare host | **11** |

- Count **real cores**, not hyper-threads
- Take the **busiest** weeks, not the average of the year
- No numbers yet? Start with **4 vCPUs per core**, then measure **CPU ready**. Up to 5% for each vCPU is fine

## Memory

`memory = memory of all machines + about 5%`

- Plan production **without sharing out more than you have**. Then nothing gets slow when a host fails
- **Spare host:** everything must fit on one host less. 10 hosts with 1 TB each: plan for 9 TB
- **Swapping** on a host means that memory is short. Find out why, straight away

## vSAN Space

From 100 TB raw, with 30% kept free:

| Protection | Hosts, at least | You can use |
|---|---|---|
| Two copies (RAID 1) | 3 | 35 TB |
| RAID 5 (2+1), ESA with 3 to 5 hosts | 3 | 47 TB |
| RAID 5 (3+1), OSA | 4 | 52 TB |
| RAID 5 (4+1), ESA | 6 | 56 TB |
| RAID 6 (4+2) | 6 | 47 TB |

- vSAN itself needs some space too, so you get **a little less**. Use Broadcom's vSAN sizing tool before you buy
- In **vSAN 9.1** with *Auto-RAID*, 3 to 5 hosts use RAID 5 (2+1), and larger clusters RAID 6
- vSAN moves data around when a disk is **80%** full. Stay below that ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/designing-and-sizing-a-virtual-san-cluster/sizing-a-virtual-san-datastore/planning-capacity-in-virtual-san.html))

Too full already? See [vSAN capacity alarm](../../virtualization/vmware/topics/scenarios/vsan-capacity-alarm.md).

## Arrays and Snapshots

- **Thin volumes:** add up what you promised, and divide by the real space. **Above 2**, look at it every week. What counts is how full the **real** space is
- **Savings** differ a lot: measure your own. Video, pictures and encrypted data hardly shrink

`snapshot space = size × change per day × days kept`

Example: 1,000 GB, 5% change each day, kept for 7 days = **350 GB**.

## Network and Fibre Channel

| Ethernet | About, in one direction | Small 4 KB requests, at most |
|---|---|---|
| 1 Gbit/s | 110 MB/s | 28,000 per second |
| 10 Gbit/s | 1,100 MB/s | 280,000 |
| 25 Gbit/s | 2,800 MB/s | 700,000 |

| Fibre Channel | In one direction |
|---|---|
| 8 Gbit/s | 800 MB/s |
| 16 | 1,600 MB/s |
| 32 | 3,200 MB/s |
| 64 | 6,400 MB/s |

- This is what the **cable** can do. The storage is usually the limit
- **Two ports, but plan for one.** When one fails, the other has to carry everything
- **vSAN:** 10 Gbit/s at least, and **25** for ESA

An older version of this page said that 1 Gbit/s only does 200 requests per second. That was wrong by more than 100 times.

## When to Order

| What | Look at it | Order now |
|---|---|---|
| Processors, whole cluster | 60% | 75% |
| Memory | 70% | 85% |
| Datastore or volume | 75% | 85% |
| vSAN | 70% | 80% |
| Backup storage | 80% | 90% |
| Network port | 50% | 70% |

These are starting points. Delivery can take **weeks or months**, so count back from the day when it's full.

`full in days = free space ÷ growth per day`

??? info "Sheet to fill in"

    | | Now | In 1 year | In 3 years |
    |---|---|---|---|
    | Machines | | | |
    | vCPUs | | | |
    | Cores needed | | | |
    | Memory (TB) | | | |
    | Space used (TB) | | | |
    | Backup space (TB) | | | |
    | Busiest network port | | | |

    `later = now × (1 + growth) ^ years`. With 20% a year, 100 becomes 173 after 3 years.

## See also

- [Storage Design](../../storage/storage-design/index.md)
- [VMware Platform Design Decisions](../../virtualization/vmware/reference/design-decisions/index.md)
- [vSAN — Design Standards](../../virtualization/vmware/products/vsan/architecture/design-standards.md)
