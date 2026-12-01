---
tags:
  - architecture
  - vmware
  - vxrail
description: "VxRail integrates natively with vCenter, NSX-T, Aria Operations, and Dell SupportAssist. External CMDB and monitoring integrations consume the VxRail..."
---
# VxRail — Integrations

<div class="kb-summary">
VxRail integrates natively with vCenter, NSX-T, Aria Operations, and Dell SupportAssist. External CMDB and monitoring integrations consume the VxRail Manager REST API.

*Applies to: VxRail 7.x · 8.x*
</div>
![VxRail — Integrations](../../../../../assets/virtualization-vmware-vxrail-architecture-integrations.svg)

## vCenter Integration

VxRail Manager embeds a vCenter Server plugin that adds HCI-specific capabilities:

| Feature | Description |
|---|---|
| VxRail plugin tab | Cluster health, LCM bundle status, node expansion wizard |
| vSAN datastore | Automatically created and managed by VxRail Manager |
| HA / DRS | Configured by VxRail at deployment; treat as standard vSphere HA/DRS |
| vCenter appliance | Can be embedded on VxRail (VxRail-managed vCenter) or external |

**External vCenter**: VxRail Manager manages the ESXi and vSAN layers; vCenter manages the VM and DRS layers independently.

## NSX-T Integration

| Aspect | Detail |
|---|---|
| Overlay networking | VxRail nodes act as ESXi Transport Nodes in the NSX-T fabric |
| VDS configuration | NSX-T VDS is deployed on VxRail nodes via standard NSX-T host prep |
| LCM compatibility | NSX-T version must be validated in the VxRail Compatibility Matrix before upgrade |
| Network requirement | TEP VLAN required; 9000 MTU on TEP VMkernel |

## Aria Operations Integration

| Management Pack | Data Collected | Configuration |
|---|---|---|
| vCenter adapter | VMs, hosts, cluster, vSAN performance | Standard Aria Ops vCenter adapter |
| vSAN adapter (built-in) | Disk group health, vSAN capacity, IOPS | Part of vCenter adapter — no separate config |
| VxRail Management Pack | VxRail Manager health, LCM status, firmware versions | Install VxRail MP from VMware Marketplace |

## Dell SupportAssist Integration

SupportAssist (formerly "Secure Remote Services") provides:

| Function | Detail |
|---|---|
| Proactive monitoring | Dell monitors hardware health; opens support cases automatically on failure |
| Remote support tunnel | Dell engineers can open a secure session with customer approval |
| Firmware update eligibility | SupportAssist registration required for LCM bundle downloads |

Configure SupportAssist during initial VxRail deployment — it cannot be retrofitted easily without re-running the VxRail initialisation workflow.

## VxRail Manager REST API


!!! danger "Sign-in command removed"
    It put a password in the command and skipped the certificate check. Use a secure way to sign in from Dell's guide for your version. If you used a real password in an old command or script, tell your security team. If an upgrade or other change is running, ask Dell support before you change it. The safety advice is general guidance, not a Dell procedure. Other versions weren't checked.

## CMDB Integration

VxRail nodes and the vSAN datastore should be registered in the CMDB:

| CI Type | Source of Truth | Sync Method |
|---|---|---|
| VxRail node | VxRail Manager API `/hosts` | Script or ServiceNow Discovery via MID Server |
| vSAN datastore | vCenter API | ServiceNow Discovery or Aria Automation CMDB sync |
| VxRail Manager VM | vCenter | Auto-discovered by ServiceNow Discovery |

## See also

- [VxRail — How It Works (VMware Platform)](../how-it-works/)
- [VxRail — Deploy](../../deploy/)
