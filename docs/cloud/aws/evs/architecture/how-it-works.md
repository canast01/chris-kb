---
tags:
  - architecture
  - aws
description: "Amazon EVS runs VMware Cloud Foundation on dedicated bare-metal EC2 instances inside your VPC. The cluster nodes are physical hosts you don't share with..."
---
# Amazon EVS — How It Works

<div class="kb-summary">
Amazon EVS runs VMware Cloud Foundation on dedicated bare-metal EC2 instances inside your VPC. The cluster nodes are physical hosts you don't share with other tenants; VMware components run natively, not in VMs.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![Amazon EVS — How It Works](../../../../assets/cloud-aws-evs-architecture-how-it-works.svg)

```d2
direction: right

ONPREM: "ONPREM" {shape: rectangle}
DX: "DX" {shape: rectangle}
VPC: "VPC" {shape: rectangle}
MGMT: "MGMT" {shape: rectangle}
VTEP: "VTEP" {shape: rectangle}
T0: "T0" {shape: rectangle}
T1: "T1" {shape: rectangle}
WL: "WL" {shape: rectangle}

ONPREM -> DX
DX -> VPC
VPC -> MGMT
VPC -> VTEP
VPC -> T0
T0 -> T1
T1 -> WL
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "Admin" as ADM
participant "AWS Console / CLI" as AWS
participant "EVS Control Plane" as EVS
participant "VPC\n(customer)" as VPC
participant "ESXi Hosts\n(on Nitro)" as ESX
participant "vCenter Server" as VC

ADM -> AWS: Create EVS environment
AWS -> EVS: Provision Nitro bare-metal
EVS -> VPC: Deploy into customer VPC
EVS -> ESX: Bootstrap ESXi on Nitro
EVS -> VC: Deploy vCenter + vSAN
VC --> EVS: SDDC ready
EVS --> ADM: Management URL

note over VPC,ESX: Traffic stays within AWS region.\nOn-prem connectivity via Direct Connect / VPN.
@enduml
```

## Bare-Metal Host Model

EVS runs ESX on EC2 bare-metal instances in your VPC. The supported instance types are listed in [Supported VCF versions and instance types](https://docs.aws.amazon.com/evs/latest/userguide/versions-provided.html) (instance-store sizes from the [EC2 storage-optimized specifications](https://docs.aws.amazon.com/ec2/latest/instancetypes/so.html)). EVS never offered i3en.metal, and vSAN OSA is not supported on EVS.

| Instance | vCPU | RAM | NVMe Storage | vSAN Mode |
|---|---|---|---|---|
| i4i.metal | 128 | 1,024 GiB | 30 TB (8 × 3,750 GB) | ESA (VCF 5.2.x and 9.x) |
| i7i.metal-24xl | 96 | 768 GiB | 22.5 TB (6 × 3,750 GB) | ESA (VCF 5.2.x and 9.x) |
| i7i.metal-48xl | 192 | 1,536 GiB | 45 TB (12 × 3,750 GB) | ESA (VCF 5.2.2 and 9.x) |
| r7i.metal-24xl | 96 | 768 GiB | None (diskless) | No vSAN; external principal storage, VCF 9.x only |
| r7i.metal-48xl | 192 | 1,536 GiB | None (diskless) | No vSAN; external principal storage, VCF 9.x only |

In EVS-deployed mode (VCF 5.2.x), when you create an environment, AWS provisions ESXi on each bare-metal instance automatically. In Self-deployed mode (VCF 9.x) you add hosts and install VCF yourself. You never interact with a bare-metal console or install an OS. By the time the cluster reaches the CREATED state, you have a fully-formed vCenter cluster visible in vSphere Client — hosts joined, vSAN configured, and NSX-T Manager reachable. Each host:

- Runs ESXi directly on hardware (no hypervisor underneath)
- Has two identically configured ENIs in the VMkernel management VLAN subnet (one active, one standby)
- Contributes local NVMe disks to a vSAN ESA cluster (diskless r7i hosts use external storage instead)
- Is billed as an EC2 instance; EVS-deployed mode creates four hosts, Self-deployed mode sets no EVS minimum

## VPC Integration

Amazon EVS creates one VLAN subnet per VCF traffic type in your VPC (`--initial-vlans`: vmkManagement, vmManagement, vMotion, vSan, vTep, edgeVTep, nsxUplink, hcx and two expansion VLANs). Each VLAN subnet is /28 to /24 and cannot be changed after the environment is created. Each host gets two identically configured ENIs in the VMkernel management VLAN subnet, one active and one standby ([create-environment](https://docs.aws.amazon.com/cli/latest/reference/evs/create-environment.html), [list-environment-hosts](https://docs.aws.amazon.com/cli/latest/reference/evs/list-environment-hosts.html)).

| VMkernel | Purpose | Subnet |
|---|---|---|
| Management | ESXi host management, DCUI access, vCenter communication | vmkManagement VLAN (/28 to /24) |
| vMotion | Live VM migration traffic between hosts | vMotion VLAN (/28 to /24) |
| vSAN | vSAN storage traffic between hosts | vSan VLAN (/28 to /24) |
| VTEP | NSX-T Geneve tunnel endpoints for overlay traffic | vTep VLAN (/28 to /24) |

The VPC route table is the underlay. It controls how bare-metal ENIs reach other subnets, Direct Connect, or Transit Gateway. NSX-T is a pure overlay that tunnels workload traffic inside Geneve frames on top of the VPC underlay — you never configure VPC routes for individual workload VM IPs; you only route the T0 uplink ENI.

```text
VPC → Subnet per VMkernel type:
  Management subnet: vCenter, SDDC Manager, ESXi DCUI, vSAN management VMkernel
  VTEP subnet:       NSX-T Geneve tunnel traffic between hosts
  VM network:        T1 router downlinks; workload VM traffic exits via T0 → ENI → VPC routing
  Transit Gateway:   Connect EVS VPC to other VPCs or on-premises via Direct Connect
```

## vSAN Architecture

EVS clusters use vSAN ESA; vSAN OSA is not supported ([VCF feature support](https://docs.aws.amazon.com/evs/latest/userguide/vcf-feature-support.html)). Diskless r7i hosts (VCF 9.x) have no vSAN and use external principal storage such as Amazon FSx for NetApp ONTAP.

**ESA (Express Storage Architecture)** — used on all EVS hosts with local NVMe. All NVMe drives form a single storage pool; there is no separate cache tier. Compression and deduplication are built into the I/O path and run inline. ESA delivers lower latency and higher throughput than OSA for the same raw capacity, and is the recommended choice for new EVS deployments.

vSAN protection is governed by Storage Policy Based Management (SPBM) policies:

| Policy | Method | Min Hosts | Failure Tolerance |
|---|---|---|---|
| RAID-1 FTT=1 | Mirroring (2 copies) | 3 | 1 host failure |
| RAID-5 FTT=1 | Erasure coding (4+1P) | 4 | 1 host failure, less capacity used |
| RAID-6 FTT=2 | Erasure coding (4+2P) | 6 | 2 host failures |
| RAID-1 FTT=2 | Mirroring (3 copies) | 5 | 2 host failures |

```bash
# EVS uses vSAN ESA only (OSA is not supported)
# Hosts with local NVMe (i4i, i7i) run vSAN ESA; set FTT >= 1 at VCF bringup
# EVS-deployed mode starts with 4 hosts; Broadcom recommends 4+ for production

# Storage policy example for EVS workloads
# SPBM policy: RAID-1 FTT=1 (2 copies; 1 host failure tolerated)
# An EVS environment runs in one Availability Zone (no multi-AZ stretched cluster)
```

## NSX-T Overlay Network

NSX-T on EVS uses the Geneve tunneling protocol. Each ESXi host has a dedicated VTEP ENI attached in the VTEP subnet. Geneve frames encapsulate workload VM traffic and are forwarded between hosts through VPC routing — the VPC treats the frames as ordinary IP packets.

The logical router topology follows a two-tier model:

- **T0 Gateway (Tier-0)**: the north-south perimeter router. Its uplinks sit on the NSX uplink VLAN subnet, where the NSX Edges peer over BGP with two Amazon VPC Route Server endpoints (`--connectivity-info` takes the two route server peer IDs). Route Server learns the workload segment CIDRs the T0 advertises and propagates them into the associated VPC route tables. This is how on-premises hosts or other VPC resources reach EVS workload VMs.
- **T1 Gateways (Tier-1)**: one per tenant, application, or network zone. T1 routers connect to logical segments on the south side and peer with the T0 on the north side. Distributed routing happens at the hypervisor level; inter-segment traffic never leaves the host for east-west flows.

```text
NSX-T on EVS uses Geneve tunnels over dedicated ENIs:

  On-premises DC → Direct Connect → Transit Gateway → VPC (T0 uplink)
                                           T0 Router (BGP to VPC Route Server)
                                           T1 Routers (per tenant/segment)
                                           Logical Segments (VM networks)
                                           Distributed Firewall (micro-segmentation)

Key difference from on-prem: No physical switches managed by you.
AWS VPC routing tables = underlay network. NSX-T is pure overlay on top.
```

## VCF Management Stack

All VCF management components run as VMs on the EVS cluster itself — they consume vSAN storage (or external principal storage on diskless hosts) and ESXi compute from the same cluster they manage. In EVS-deployed mode (VCF 5.2.x) AWS provisions these VMs as part of environment creation; in Self-deployed mode (VCF 9.x) you deploy them with the VCF Installer.

| Component | Role | HA Model |
|---|---|---|
| SDDC Manager | Host lifecycle, patching, upgrades, VCF domain management | Single VM; protected by vSphere HA |
| vCenter Server | VM inventory, DRS, vSphere HA, vSAN cluster management | Single VM; VCHA optional for active-passive HA |
| NSX Manager (3-node) | SDN control plane, policy API, distributed firewall enforcement | 3-node active-active cluster; N+1 resilience |
| NSX Edge nodes | T0/T1 data plane for north-south traffic, BGP peering | One Edge cluster of two Edge nodes, Active/Standby (one Tier-0 per environment) |

SDDC Manager controls the entire VCF domain lifecycle: host commissioning, decommissioning, VCF bundle downloads, and coordinated upgrades across vCenter, NSX, and ESXi. Because SDDC Manager runs inside the cluster, you access it through the management subnet — the same ENI used for vCenter access.

## VCF Component Versions

EVS supports VCF 5.2.1/5.2.2 (EVS-deployed) and, since 2026-07-06, VCF 9.0 and 9.1 (Self-deployed) — see [Supported VCF versions](https://docs.aws.amazon.com/evs/latest/userguide/versions-provided.html). Per [Update and upgrade](https://docs.aws.amazon.com/evs/latest/userguide/evs-lifecycle-mgmt.html), AWS manages:
- The EC2 bare-metal hosts and their firmware (scheduled maintenance)
- The initial VCF installation in EVS-deployed mode only

You manage:
- AWS networking after deployment (route tables, security groups, NACLs, Route Server)
- ESX host health monitoring and remediation (replace a failed host through the EVS console or API)
- VCF lifecycle (patches, updates and upgrades)
- VM workloads
- NSX-T policies
- vSAN storage policies

## See also

- [Amazon EVS — Design Standards](../design-standards/)
- [Amazon EVS — Deploy](../../deploy/)
- [Amazon EVS — Integrations](../integrations/)
