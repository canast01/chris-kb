---
tags:
  - azure
description: "Azure retirements with dates from Microsoft: VM sizes, disk encryption, NSG flow logs, Entra Connect, reservations, and what has already ended, plus how to find your own."
---
# Azure — Release Notes

<div class="kb-summary">
Azure has no versions. New things arrive every week, and old ones are switched off on a fixed date. This page lists the dates that matter to people who run servers.

*Applies to: Azure*
</div>

```d2
direction: right

m: "Microsoft announces\nthe end"
h: "Service Health:\nadvisory"
t: "Your ticket\nwith a date"
d: "End date"

m -> h -> t -> d
```

*Checked against Microsoft's pages on December 22, 2026.*

## What ends soon

| Date | What | What to do | Source |
|---|---|---|---|
| February 1, 2027 | New reservations for computing can no longer be exchanged | [Reservations](cost/reservations/index.md) | [Microsoft](https://learn.microsoft.com/azure/cost-management-billing/reservations/exchange-and-refund-azure-reservations) |
| **April 7, 2027** | Entra Connect Sync older than 2.6.84.0 stops synchronizing | [Integration](architecture/integrations/index.md#active-directory) | [Microsoft](https://learn.microsoft.com/entra/identity/hybrid/connect/reference-connect-version-history) |
| September 30, 2027 | Flow logs of security groups (NSG) | Change to flow logs of the virtual network: [Network Watcher](networking/network-watcher/index.md) | [Microsoft](https://learn.microsoft.com/azure/network-watcher/nsg-flow-logs-overview) |
| May 1, 2028 | VM sizes D, Ds, Dv2, Dsv2 | Change the size: [VM Sizes](compute/index.md) | [Microsoft](https://learn.microsoft.com/azure/virtual-machines/sizes/retirement/retired-sizes-list) |
| September 15, 2028 | Azure Disk Encryption | [Encryption](security/encryption/index.md#encryption-at-host) | [Microsoft](https://learn.microsoft.com/azure/virtual-machines/disk-encryption-overview) |
| November 15, 2028 | VM sizes Av2, Amv2, B (first version) | Change the size | [Microsoft](https://learn.microsoft.com/azure/virtual-machines/sizes/retirement/retired-sizes-list) |
| November 15, 2029 | VM sizes Dv3, Dsv3 | Change the size | [Microsoft](https://learn.microsoft.com/azure/virtual-machines/sizes/retirement/retired-sizes-list) |

## What has already ended

| Date | What | If you still have it |
|---|---|---|
| September 2026 | VPN gateways without zones (VpnGw1–5) are being replaced | Change to the sizes with AZ: [VPN Gateway](networking/vpn-gateway/index.md) |
| March 31, 2026 | Unmanaged disks | Change to managed disks |
| March 31, 2026 | New networks get private subnets | Set up a way out: [Virtual Network](networking/virtual-network/index.md) |
| September 30, 2025 | Basic Load Balancer | Still runs, but without support: [Load Balancer](networking/load-balancer/index.md) |
| August 31, 2024 | Log Analytics agent (MMA, OMS). Since March 2, 2026, its data can stop at any time | [Azure Monitor Agent](monitoring/azure-monitor/index.md) |

## What affects you?

1. **Advisor** → **Workbooks** → **Service Retirement**: shows your own resources.
2. **Service Health** → **Health advisories**.
3. Old VM sizes in all subscriptions, with **Resource Graph Explorer**:

```kusto
resources
| where type == "microsoft.compute/virtualmachines"
| extend size = tostring(properties.hardwareProfile.vmSize)
| where size matches regex @"^Standard_(D[0-9]+(_v[23])?|DS[0-9]+(_v2)?|D[0-9]+s_v3|A[0-9]+m?_v2|B[0-9]+(ls|ms|s))$"
| summarize VMs = count() by size, location
```

## Kubernetes (AKS)

AKS supports the three newest minor versions. Each ends about one year after it becomes generally available:

| Version | Available since | End of support | Source |
|---|---|---|---|
| 1.35 | March 2026 | March 2027 | [Microsoft](https://learn.microsoft.com/azure/aks/supported-kubernetes-versions) |
| 1.36 | June 2026 | June 2027 | [Microsoft](https://learn.microsoft.com/azure/aks/supported-kubernetes-versions) |
| 1.37 | October 2026 | October 2027 | [Microsoft](https://learn.microsoft.com/azure/aks/supported-kubernetes-versions) |

- **Version 1.34 ended in November 2026.** With long-term support (LTS), it runs until November 2027.
- Version 1.38 is planned for February 2027.
- Without LTS, upgrade one minor version at a time.

## Azure CLI

Version **2.94.1** is from December 8, 2026. The Windows package for 32 bits no longer exists. Look at yours with `az version`, and update with `az upgrade`. In pipelines, set a fixed version and update it on purpose.

## New things

[Azure Updates](https://azure.microsoft.com/updates/) shows everything, with a filter by service. A feature marked as *Preview* has no guarantee: don't use it for production.

## See also

- [Service Health](monitoring/service-health/index.md)
- [Azure — Install & Upgrade](operations/install-upgrade/index.md)
