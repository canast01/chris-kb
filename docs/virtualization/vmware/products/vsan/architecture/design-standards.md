---
tags:
  - architecture
  - vmware
  - vsan
  - vsphere-8
description: "Rules for vSAN: number of hosts, network, storage policies, free space and stretched clusters, with a worked example for the size."
---
# vSAN — Design Standards

<div class="kb-summary">
How many hosts, which policy, and how much space? The rules, with one example to calculate along.

*Applies to: vSAN 9.x and vSAN 8.0 U3*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
v: "What the VMs need"
p: "Add protection\n(policy)"
f: "Keep 30 %\nfree"
h: "Divide by the hosts,\nwith one missing"
v -> p -> f -> h
```
## The Rules

| Topic | Rule |
|---|---|
| Hosts | one more than the policy needs. Otherwise vSAN can't repair itself after a failure |
| All the same | same CPU, memory and disks in every host |
| Hardware | only what's on [Broadcom's list](https://compatibilityguide.broadcom.com/) |
| Network | **ESA:** 25 GbE, at least 10. **OSA** with flash: 10 GbE. Two cards for each host |
| MTU | the same everywhere. 1500 works. 9000 helps a little |
| Memory | **ESA:** at least 128 GB in each host |
| Free space | plan with 30 % |

ESA is the newer type of vSAN, with NVMe disks only. OSA is the older one, with disk groups.

## Storage Policies

FTT means how many failures the data survives.

| Policy | Hosts needed | Better | 1 TB needs |
|---|---|---|---|
| FTT 1, mirror (RAID-1) | 3 | 4 | 2 TB |
| FTT 1, RAID-5 with OSA | 4 | 5 | 1.33 TB |
| FTT 1, RAID-5 with ESA | 3 | 4 | 1.5 TB. From 6 hosts: 1.25 TB |
| FTT 2, RAID-6 | 6 | 7 | 1.5 TB |
| FTT 2, mirror (RAID-1) | 5 | 6 | 3 TB |

- **With ESA,** RAID-5 and RAID-6 are as fast as a mirror. Use RAID-6 from **7 hosts** on, and RAID-5 below that
- **vSAN 9.1** with ESA can choose the best protection itself (*Auto-RAID*)
- **With OSA,** a mirror is faster when much is written
- Give policies names that say what they do: `VSAN-T1-FTT2-RAID6`
- Leave the checksum **on**. It finds damaged data

## Free Space

Under cluster → **Configure → vSAN → Services → Reservations and Alerts**, switch on *Operations reserve* and *Host rebuild reserve*. vCenter then works out how much must stay free.

| Alarm | Comes at |
|---|---|
| Yellow | **70 %** full, or earlier |
| Red | **90 %** full, or earlier |

"Earlier" depends on the two reserves ([KB 326889](https://knowledge.broadcom.com/external/article/326889)). At yellow, order disks or hosts. Don't wait for red.

## Calculate the Size

**Example:** 200 VMs, each with 4 vCPUs, 16 GB of memory and 200 GB of data. 6 hosts, OSA, RAID-5. **One host may fail**, so 5 must be enough.

| What | Calculation | For each host |
|---|---|---|
| CPU | 800 vCPUs, 4 for each core = 200 cores, on 5 hosts | **40 cores** |
| Memory | 3,200 GB on 5 hosts = 640 GB, and some for ESXi and vSAN | **768 GB** |
| Disks | 40 TB × 1.33 = 53 TB. With 30 % free: 76 TB, on 5 hosts | **15.2 TB**, so 2 × 7.68 TB |

!!! warning "The old example was too small"
    It calculated 542 GB of memory and then recommended 512 GB. It also forgot that one host can fail. Did you order hosts with it? Calculate again.

**What fits, with 30 % free:**

| Hosts | Disks in each | Policy | Room for data |
|---|---|---|---|
| 2 and a witness | 2 × 3.84 TB | RAID-1 | about 5 TB |
| 4, OSA | 2 × 7.68 TB | RAID-5 | about 32 TB |
| 6, OSA | 2 × 7.68 TB | RAID-5 | about 48 TB |
| 8 | 4 × 7.68 TB | RAID-6 | about 115 TB |

Before you buy, use [Broadcom's vSAN sizer](https://vcf.broadcom.com/tools/vsansizer/home). It also knows your disks, and how busy the VMs are.

## Stretched Cluster

| Between | Needs |
|---|---|
| The two sites | 10 Gbit/s or more, and **less than 5 ms** there and back |
| A site and the witness | 2 Mbit/s for every 1,000 components. 200 ms is fine with up to 10 hosts on each site |

The witness needs a **third** place. It must not be in one of the two sites.

| What fails | What happens |
|---|---|
| One site | HA starts its VMs on the other site |
| The link between the sites | The **preferred** site goes on. VMs of the other site start there again |
| Only the witness | The VMs go on running. Repair it soon |
| A site, and then the witness | since 7.0 U3 the data stays available, if there was some time in between |

- **Each site needs room for all VMs** of both sites
- Use DRS rules with *should*, not *must*. Otherwise HA can't start the VMs on the other site

Sources: [Stretched cluster guide](https://www.vmware.com/docs/vsan-stretched-cluster-guide), [Bandwidth](https://www.vmware.com/docs/vmw-vsan-stretched-cluster-bandwidth-sizing), [Sizing hosts](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/vsan-deployment-administration-and-monitoring/vsan-planning-and-deployment/designing-and-sizing-a-virtual-san-cluster/designing-and-sizing-virtual-san-hosts.html).

## See also

- [vSAN — How It Works](how-it-works.md)
- [vSAN — Deploy](../deploy/index.md)
- [Broadcom's limits for each version](https://configmax.broadcom.com/)
