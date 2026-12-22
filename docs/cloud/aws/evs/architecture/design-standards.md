---
tags:
  - aws
  - architecture
  - vmware
description: "Design rules for Amazon EVS: address plan, number of hosts, vSAN ESA policies, usable space, high availability and limits."
---
# Amazon EVS: Design

<div class="kb-summary">
The address plan, the zone and the VPC can't be changed later. Decide them first and carefully. Host count and policies can still change.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: down

fix: "Can't be changed later" {
  z: "Zone"
  v: "VPC"
  s: "Ranges of the\n10 VLAN subnets"
  h: "HCX public or private"
}
chg: "Can change" {
  n: "Number of hosts"
  p: "vSAN policies"
  r: "VM networks in NSX"
}

fix -> chg: "decide first"
```

## Address plan

| Item | Rule |
|---|---|
| VPC | IPv4, /22 or larger, only for this one environment |
| Service access subnet | /24 recommended |
| 10 VLAN subnets | /28 to /24 each. `vmkManagement`, `vMotion`, `vSan` and `vTep` have to be the same size |
| VM networks in NSX | Outside the VPC range |
| All of them | No overlap with your data center and your other VPCs |

If every subnet is a /24, you need 11 of them. A /22 has only 4, so take a **/20**.

!!! tip "Don't save addresses here"
    A /28 has 16 addresses, and AWS keeps 5 of them. That leaves room for only 11 hosts, and you can't make the subnet larger later.

## Number of hosts

- **VCF 5.2.x:** starts with 4 hosts.
- **VCF 9.x:** follow Broadcom's minimum for your type of installation.
- Up to 32 hosts per environment. The default quota is **5**, so ask for more early.
- Plan the quota for **one extra host**. When you replace a host, the new one comes before the old one leaves.

## vSAN policies

These numbers are for vSAN **ESA**. Tables for the older OSA show other values.

| Policy | Failures it survives | Hosts at least | Raw space for 1 TB |
|---|---|---|---|
| RAID-1, FTT 1 | 1 | 3 | 2 TB |
| RAID-5, 2+1 | 1 | 3 | 1.5 TB |
| RAID-5, 4+1 | 1 | 6 | 1.25 TB |
| RAID-6, 4+2 | 2 | 6 | 1.5 TB |
| RAID-1, FTT 2 | 2 | 5 | 3 TB |

vSAN ESA chooses between the two RAID-5 types by the number of hosts. **FTT 0 isn't allowed on EVS.**

- **4 or 5 hosts:** RAID-5.
- **6 hosts or more:** RAID-6. It survives a second failure while you replace a host.

With the minimum number of hosts, vSAN can't rebuild the data after a failure, because there's no free host to rebuild on. One host more solves this.

## How much space is left

Example with 4 × i4i.metal and RAID-5 (2+1):

| Step | Value |
|---|---|
| Raw: 4 × 30 TB | 120 TB |
| Keep 30% free for rebuilds and work space | 84 TB |
| Divided by 1.5 for RAID-5 | **about 56 TB for VMs** |

Compression can make it more, but don't plan with it. AWS Health warns you when a cluster is **70%** full.

## High availability

| Risk | Protection |
|---|---|
| One host fails | vSphere HA restarts the VMs. Reserve the power of one host (25% with 4 hosts) |
| Hosts fail together | Partition placement group. You choose it **when you add the first host** |
| Edge node fails | The second Edge node, on another host |
| No spare server in the zone | Capacity Reservation, or a spare host in the cluster |
| The zone fails | A second environment elsewhere, and copies of the VMs there |

**A stretched cluster over two zones isn't possible.** vSphere Fault Tolerance isn't supported either.

## Licences

You bring a VCF subscription from Broadcom. For 4 hosts you need at least:

| Type | Cores | vSAN |
|---|---|---|
| i4i.metal | 256 | 110 TiB |
| i7i.metal-24xl | 192 | 82 TiB |
| i7i.metal-48xl | 384 | 164 TiB |

One key works in only one environment. Every new host needs more cores, so check the keys before you add one.

## Checklist

- [ ] Range is free in the data center and in all VPCs
- [ ] Subnets are large enough for the hosts of the next years
- [ ] Quotas raised: hosts, vCPUs, plus one spare host
- [ ] Transit gateway planned, with static routes for the VM networks
- [ ] HCX private or over the internet: decided
- [ ] Placement group: decided
- [ ] Backup and recovery in another zone: planned

## Sources

- [Plan your VPC and VLAN subnets](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-sizing.html)
- [Size your environment](https://docs.aws.amazon.com/evs/latest/userguide/plan-sizing.html)
- [Plan for resilience and recovery](https://docs.aws.amazon.com/evs/latest/userguide/plan-resilience.html)
- [VCF licensing](https://docs.aws.amazon.com/evs/latest/userguide/vcf-license-mgmt.html)
- [RAID-5 and RAID-6 with vSAN ESA (VMware blog)](https://blogs.vmware.com/cloud-foundation/2022/09/02/raid-5-6-with-the-performance-of-raid-1-using-the-vsan-express-storage-architecture/)

## See also

- [How it works](how-it-works.md)
- [Deploy](../deploy/index.md)
