---
tags:
  - certifications
  - vmware
description: "VMware products for the exams: what each part of VCF 9 does, what vSphere Foundation includes, and which exam asks about it."
---
# VMware Products for the Exams

<div class="kb-summary">
What each part of VCF does, and which exam asks about it.

*Applies to: VMware certifications for VCF and vSphere Foundation 9.0, checked on 2026-12-31*
</div>

## The parts

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
o: "VCF Automation:\nself-service"
p: "VCF Operations:\nmonitor and manage"
n: "NSX: networks"
v: "vCenter: control"
e: "ESX and vSAN:\nservers and storage"
o -> v
p -> v
n -> v
v -> e
```

| Product | Does | Our pages |
|---|---|---|
| ESX | Runs the VMs | [ESX](../../../virtualization/vmware/products/esxi/index.md) |
| vCenter | Controls hosts and clusters | [vCenter](../../../virtualization/vmware/products/vcenter/index.md) |
| vSAN | Makes one storage from the disks in the hosts | [vSAN](../../../virtualization/vmware/products/vsan/index.md) |
| NSX | Virtual networks, gateways, firewall | [NSX](../../../virtualization/vmware/products/nsx/index.md) |
| SDDC Manager | Creates and changes domains | [Cloud Foundation](../../../virtualization/vmware/products/vmware-cloud-foundation/index.md) |
| VCF Operations | Health, capacity, licences, passwords | [Operations](../../../virtualization/vmware/products/aria-operations/index.md) |
| VCF Automation | Self-service for teams | [Automation](../../../virtualization/vmware/products/aria-automation/index.md) |
| Supervisor and VKS | Kubernetes on vSphere | [Kubernetes on vSphere](../../../virtualization/vmware/products/tanzu/index.md) |

## Which exam asks about it

| | VCF Administrator | vSphere Foundation Administrator |
|---|---|---|
| ESX, vCenter, vSAN | Yes | Yes |
| VCF Operations | Yes | Yes |
| Kubernetes (Supervisor) | Yes | Yes |
| Workload domains, VCF Automation | Yes | No |

**Not in these exams, but often used with them:** [Site Recovery](../../../virtualization/vmware/products/srm/index.md), [vSphere Replication](../../../virtualization/vmware/products/vsphere-replication/index.md), [Horizon](../../../virtualization/vmware/products/horizon/index.md) and [PowerCLI](../../../virtualization/vmware/products/powercli/index.md).

Sources: [Administrator](https://docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide), [vSphere Foundation Administrator](https://docs.broadcom.com/doc/vmware-vsphere-foundation-administrator-exam-guide).
