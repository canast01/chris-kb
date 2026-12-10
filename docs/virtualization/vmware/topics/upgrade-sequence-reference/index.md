---
tags:
  - vmware
description: "Upgrade Sequence Reference reference covering Correct Upgrade Order, Why Order Matters, VCF (VMware Cloud Foundation) Sequence, Compatibility Matrix..."
---
# Upgrade Sequence Reference

<div class="kb-summary">
Upgrade Sequence Reference reference covering Correct Upgrade Order, Why Order Matters, VCF (VMware Cloud Foundation) Sequence, Compatibility Matrix References, Key Version Constraints and 1 more sections.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: down

correct_upgrade_order: "Correct Upgrade Order" {shape: rectangle}
why_order_matters: "Why Order Matters" {shape: rectangle}
vcf_vmware_cloud_foundation_sequence: "VCF (VMware Cloud Foundation) Sequence" {shape: rectangle}
compatibility_matrix_references: "Compatibility Matrix References" {shape: rectangle}
key_version_constraints: "Key Version Constraints" {shape: rectangle}
maintenance_window_planning: "Maintenance Window Planning" {shape: rectangle}

correct_upgrade_order -> why_order_matters: uses
why_order_matters -> vcf_vmware_cloud_foundation_sequence: uses
vcf_vmware_cloud_foundation_sequence -> compatibility_matrix_references: uses
compatibility_matrix_references -> key_version_constraints: uses
key_version_constraints -> maintenance_window_planning: uses
```

## Correct Upgrade Order

Upgrading VMware components in the wrong order causes compatibility failures, plugin breakage, and in worst cases requires rollback. Always follow this sequence:

<!-- b1-top -->
Upgrade order and vSAN rules here come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)).

For a standalone vSphere and vSAN cluster, Broadcom's vSAN upgrade steps run in this order:

```text
1. Management components that manage vCenter (for example VCF Operations or Aria products), per their own guides
2. vCenter
3. ESX hosts, one at a time through maintenance mode
4. vSAN disk format and object format, after every host is upgraded
```

Check each other product (NSX, SRM, backup software) against the
[Product Interoperability Matrix](https://interopmatrix.broadcom.com/Interoperability) before you start.

## Why Order Matters

| Wrong Order | Consequence |
|---|---|
| ESXi upgraded before vCenter | vCenter plugin API mismatch; host management may fail |
| NSX upgraded after ESXi | Kernel module incompatibility if NSX requires specific ESXi build |
| Aria Operations before vCenter | vCenter adapter may fail to connect post-vCenter upgrade |
| LCM not upgraded first | Product upgrade wizard blocked — LCM refuses to upgrade products without being current |
| vSAN format before all hosts upgraded | Mixed-version nodes during format upgrade may cause object inaccessibility |

## VCF (VMware Cloud Foundation) Sequence

In a VCF environment, SDDC Manager controls the upgrade sequence — do not manually upgrade components:

```text
Before the core components: VCF Operations, the VCF Operations fleet management appliance and
the VCF Operations collector must be on version 9 (upgraded or deployed).

Core components of the management domain, in order:
1. SDDC Manager and VMware Cloud Foundation services
2. NSX Manager and NSX Global Manager instances (if applicable)
3. vCenter instance
4. ESX hosts
```

The management domain must be at VCF 5.0 or later to upgrade to 9.0. Workload domains can be upgraded before or after
the management domain if all their components are compatible. Afterwards, remove the snapshots you took and back up
the new components.


## Compatibility Matrix References

| Scenario | Matrix to Check |
|---|---|
| vCenter + ESXi version pairing | [Product Interoperability Matrix](https://interopmatrix.broadcom.com/Interoperability) |
| NSX + vCenter compatibility | NSX release notes on [Broadcom TechDocs](https://techdocs.broadcom.com/) |
| ESXi + hardware (HBA, NIC) | [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/) |
| Aria product compatibility | [Product Interoperability Matrix](https://interopmatrix.broadcom.com/Interoperability) |
| VxRail version support | [VxRail Support Docs](https://www.dell.com/support/home/en-us/product-support/product/vxrail-d-series/docs) |

## Key Version Constraints

- vCenter and ESX version pairs: check the Product Interoperability Matrix
- NSX-T: each NSX release certifies specific vCenter and ESXi versions — check release notes
- SRM and vSphere Replication: check their release notes and the interoperability matrix for supported vCenter versions
- VxRail LCM bundles are tested against specific VCF/vSphere versions — only upgrade via VxRail LCM

## Maintenance Window Planning

| Component | Estimated Downtime | Notes |
|---|---|---|
| vCenter | None (management plane only) | vCenter HA: < 5 minutes |
| NSX Manager | None (data plane survives) | Management plane unavailable during upgrade |
| ESXi host (each) | None (VMs migrated by DRS) | Allow 20–40 min per host for vMotion evacuation + upgrade |
| vSAN on-disk format | None | Background operation; monitor the task in the vSphere Client |
| Aria Operations | None (monitoring gap) | ~30 min collection gap per node |
