---
tags:
  - architecture
  - aws
description: "EVS cluster sizing, AZ placement, CIDR planning, Direct Connect bandwidth requirements, and VPC design rules for production EVS deployments."
---
# Amazon EVS — Design Standards

<div class="kb-summary">
EVS cluster sizing, AZ placement, CIDR planning, Direct Connect bandwidth requirements, and VPC design rules for production EVS deployments.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![Amazon EVS — Design Standards](../../../../assets/cloud-aws-evs-architecture-design-standards.svg)

!!! warning "Diagram removed: don't use old copies"
    The diagram that was here had lost some of its labels or arrows, so it could be misleading. **Don't use saved or printed copies of it to plan or make changes.** Check the vendor's guide for your exact version instead.

## Host Type Selection

| Instance | vCPU | RAM | Raw Storage | Use Case |
|---|---|---|---|---|
| i4i.metal | 128 | 1,024 GiB | 30 TB NVMe (8×3,750 GB) | vSAN ESA; VCF 5.2.x and 9.x |
| i7i.metal-24xl | 96 | 768 GiB | 22.5 TB NVMe (6×3,750 GB) | vSAN ESA; VCF 5.2.x and 9.x |
| i7i.metal-48xl | 192 | 1,536 GiB | 45 TB NVMe (12×3,750 GB) | vSAN ESA; VCF 5.2.2 and 9.x |
| r7i.metal-24xl | 96 | 768 GiB | None (diskless) | External principal storage (e.g. FSx for NetApp ONTAP); VCF 9.x only |
| r7i.metal-48xl | 192 | 1,536 GiB | None (diskless) | External principal storage (e.g. FSx for NetApp ONTAP); VCF 9.x only |

Source: [Supported VCF versions and instance types](https://docs.aws.amazon.com/evs/latest/userguide/versions-provided.html); storage from the [EC2 specifications](https://docs.aws.amazon.com/ec2/latest/instancetypes/so.html). EVS never offered i3en.metal or r6i.metal.

- i4i/i7i hosts run vSAN ESA on local NVMe (vSAN OSA is not supported on EVS)
- All hosts in a VCF cluster must use the same instance type

## Cluster Sizing

```text
Minimum (EVS-deployed, VCF 5.2.x):
  4 hosts (EVS creates four at environment creation)
  vSAN policy: RAID-1 FTT=1
  Usable capacity: ~50% raw (metadata + slack)
  (Self-deployed VCF 9.x: no EVS minimum; follow
   the VCF topology's Broadcom minimum)

Production baseline:
  4 hosts — FTT=1 can survive 1 host failure
  Hosts: i4i.metal

Production recommended:
  6 hosts — allows FTT=2 (2 concurrent host failures tolerated)
  Or: FTT=1 with capacity headroom for host replacement without evacuation

Maximum:
  Host count per EVS environment quota
  (default 5, adjustable; EVS supports up to 32)
```

## vSAN Policy Selection

Storage Policy Based Management (SPBM) governs how vSAN protects data. Choose the policy based on the number of hosts in the cluster and the tolerance requirements for each workload.

| Policy | Protection Method | Min Hosts Required | Failure Tolerance | Overhead |
|---|---|---|---|---|
| RAID-1 FTT=1 | Mirroring — 2 data copies | 3 | 1 host failure | 2× raw space |
| RAID-5 FTT=1 | Erasure coding (4+1P) | 4 | 1 host failure | 1.33× raw space |
| RAID-6 FTT=2 | Erasure coding (4+2P) | 6 | 2 host failures | 1.5× raw space |
| RAID-1 FTT=2 | Mirroring — 3 data copies | 5 | 2 host failures | 3× raw space |

**When to use each policy:**

- **RAID-1 FTT=1** — dev/test and 3-node clusters where erasure coding is not available; also appropriate for latency-sensitive workloads where EC parity overhead is undesirable.
- **RAID-5 FTT=1** — the most space-efficient option for single-failure tolerance; use for general production workloads on 4-node or larger clusters.
- **RAID-6 FTT=2** — recommended for production workloads on 6-node clusters; protects against two simultaneous host failures; best balance of protection and space efficiency at scale.
- **RAID-1 FTT=2** — maximum protection for tier-1 databases or boot VMs; use when RAID-6 latency overhead is unacceptable and raw capacity is available.

All policies can coexist in the same cluster. Assign policies per VM via vCenter storage policy assignment. Changing a policy on a running VM triggers a background vSAN rebalance.

## Stretched Cluster Design

Not supported on Amazon EVS. An EVS environment runs in one Availability Zone: all of its VPC subnets, its hosts and any external storage must be in the same Availability Zone, so a vSAN stretched cluster across AZs (with a witness in a third AZ) cannot be built. Plan recovery from an AZ or environment failure with a second environment in another AZ or Region and a DR tool. See [Plan for resilience and recovery](https://docs.aws.amazon.com/evs/latest/userguide/plan-resilience.html) and [Supported network configurations](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-supported.html).

## VPC and CIDR Design

```text
Address plan per EVS environment (one VPC per environment):

  VPC CIDR: IPv4 /22 or larger (/20+ if every subnet is /24)
  Service access subnet: /24 recommended
  10 VLAN subnets created by EVS (--initial-vlans), each /28 to /24:
    vmkManagement, vmManagement, vMotion, vSan, vTep,
    edgeVTep, nsxUplink, hcx, expansionVlan1, expansionVlan2
  Workload VM segments: NSX overlay, routed via T0

Rules:
  - No overlap with on-premises CIDR ranges
  - All subnets in one Availability Zone; IPv4 only
  - Security groups do not apply to VLAN-subnet ENIs; use network ACLs
  - VLAN subnets cannot be added or resized after creation
```

Sizing rules are in [Plan your VPC and VLAN subnets](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-sizing.html): the VPC CIDR must be /22 or larger, and with a /24 for the service access subnet and each of the 10 VLAN subnets you need 11 /24 blocks, so choose a /20 or larger.

Each EVS environment needs its own VPC; a VPC cannot be used by more than one deployed EVS environment. Use CIDR blocks that are unique across your environments.

Amazon EVS supports IPv4 only ([Supported network configurations](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-supported.html)).

## High Availability Design

vSphere HA protects workload VMs against host failures. Configure admission control using the percentage-based reservation model rather than the slot-based model — percentage-based correctly accounts for the variable RAM footprint of VCF management VMs.

Recommended admission control settings:
- Reserve CPU and memory equivalent to 1 host (for 4-node clusters: ~25%; for 6-node: ~17%)
- Set host isolation response to "Power off and restart VMs" for production clusters
- Enable datastore heartbeating using the vSAN datastore

| Component | HA Mechanism | Notes |
|---|---|---|
| vSphere HA | Admission control, percentage-based | Restarts VMs on surviving hosts after host failure |
| NSX Manager | 3-node active-active cluster | Automatic failover; N+1 resilience; no manual action |
| SDDC Manager | vSphere HA restart | Single VM; HA restarts it on another host automatically |
| vCenter VCHA | Active-passive pair + witness | Optional but recommended for production; zero-downtime failover |
| vSAN | Policy-driven redundancy | Automatic rebuild after host failure; requires ≥30% free capacity |

vCenter VCHA (vCenter High Availability) deploys a passive clone of vCenter Server and a witness node. If the active vCenter fails, the passive node promotes automatically within 30-60 seconds. This is optional for EVS but recommended for clusters managing more than 50 VMs.

## Direct Connect Bandwidth

![Amazon EVS — Design Standards — Diagram](../../../../assets/cloud-aws-evs-architecture-design-standards-diagram.svg)`

Use Direct Connect dedicated connection (1 Gbps or 10 Gbps) for production. VPN is acceptable for small test clusters.

## Operational Design Rules

- **Maintenance windows**: host upgrades are one host at a time via vSAN evacuation; plan for 30-60 min per host
- **Replacement nodes**: you replace a failed host through the EVS console or API (add a host, then delete the failed one); vSAN rebuilds data automatically; time depends on data volume
- **vSAN slack**: keep ≥ 30% free capacity to allow host replacement without policy downgrade
- **NSX Edge sizing**: for high-throughput workloads use dedicated Edge cluster (separate hosts); don't co-locate Edge VMs on compute hosts
- **DNS**: create Route 53 private hosted zone or use on-premises DNS reachable via Direct Connect for VCF component names

## See also

- [Amazon EVS — How It Works](../how-it-works/)
- [Amazon EVS — Deploy](../../deploy/)
