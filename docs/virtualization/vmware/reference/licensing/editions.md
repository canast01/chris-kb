---
tags:
  - licensing
  - vmware
description: "VVF and VCF compared: what is in each, how to count cores with the 16-core rule, how much vSAN storage is included, and what costs extra."
---
# VMware Editions: VVF and VCF

<div class="kb-summary">
What is in each product, and how to count what you need.

*Applies to: vSphere Foundation (VVF) and VMware Cloud Foundation (VCF)*
</div>

## The short version

| | VVF | VCF |
|---|---|---|
| Good for | VMs, containers and vSAN | A private cloud with its own networks |
| vSphere, vCenter | Yes | Yes |
| vSAN per core | **0.25 TiB** | **1 TiB** |
| VCF Operations | Part of it | All |
| NSX | No | Yes |
| VCF Automation | No | Yes |
| Updates | vSphere Lifecycle Manager | VCF Operations |
| Unit | Core, subscription | Core, subscription |

## Count the cores

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Take each processor"
b: "Fewer than\n16 cores?"
c: "Count 16"
d: "Count the\nreal cores"
e: "Add all processors\nof all hosts"
a -> b
b -> c: "yes"
b -> d: "no"
c -> e
d -> e
```

| Host | Calculation | Cores to pay |
|---|---|---|
| 2 processors with 8 cores | 2 × 16 | 32 |
| 2 processors with 24 cores | 2 × 24 | 48 |
| **Both hosts** | | **80** |

Cores that are switched off in the BIOS **count too**.

```powershell
# cores to pay for each host (only reads)
Get-VMHost | Select-Object Name,
  @{N='Processors';E={$_.ExtensionData.Hardware.CpuInfo.NumCpuPackages}},
  @{N='Cores';E={$_.ExtensionData.Hardware.CpuInfo.NumCpuCores}},
  @{N='CoresToPay';E={
    $p = $_.ExtensionData.Hardware.CpuInfo.NumCpuPackages
    $c = $_.ExtensionData.Hardware.CpuInfo.NumCpuCores
    [math]::Max($c, 16 * $p)}}
```

For an order use Broadcom's own counting script. It's attached to the [counting article](https://knowledge.broadcom.com/external/article?legacyId=95927).

## Count the vSAN storage

vSAN counts the **raw size of all disks**, not the space you see in vCenter.

| Example: 4 hosts, each 2 × 20 cores | VVF | VCF |
|---|---|---|
| Cores | 160 | 160 |
| vSAN included | **40 TiB** | **160 TiB** |
| Raw disks, 4 × 15 TiB | 60 TiB | 60 TiB |
| To buy | 20 TiB | Nothing |

You can use the storage of all your cores together, also in one cluster.

## What costs extra in both

- **vDefend**: firewall between VMs, attack detection
- **Avi Load Balancer**
- **Live Recovery** with Site Recovery Manager
- More vSAN storage

vSphere Replication is **included** in both.

## From an old licence

| You have | Broadcom suggests |
|---|---|
| Enterprise Plus | VVF |
| vSphere and vSAN | VVF, with more vSAN storage if needed |
| vSphere, vSAN and NSX | VCF |

vSphere Standard and Enterprise Plus **don't exist for version 9**. Horizon doesn't belong to VMware any more. It comes from [Omnissa](../../products/horizon/index.md).

Sources: [comparison, December 2026](https://www.vmware.com/docs/vmware-cloud-foundation-9-1-feature-comparison-and-upgrade-paths), [contract terms for VVF, May 2026](https://ftpdocs.broadcom.com/cadocs/0/VVF_SPD_May2026.pdf), [counting cores and TiB](https://knowledge.broadcom.com/external/article?legacyId=95927)

## See also

- [Which licence do I need?](index.md)
- [VMware Cloud Foundation](../../products/vmware-cloud-foundation/index.md)
