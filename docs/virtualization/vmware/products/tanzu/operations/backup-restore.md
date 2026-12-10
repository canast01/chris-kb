---
description: "vSphere Supervisor backup and restore: vCenter file-based backup of Supervisor state, Velero, NSX backup and when not to back up, from Broadcom's documentation."
tags:
  - operations
  - tanzu
  - vmware

---
# Tanzu — Backup and Restore

<div class="kb-summary">
Backing up vSphere Supervisor following Broadcom's guide: include Supervisor state in vCenter file-based backups (8.0 Update 3 and later) and restore it from Workload Management, back up vSphere Pods with the Velero Plugin for vSphere and VKS cluster workloads with Velero, and back up NSX separately.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. Restoring a Supervisor is for specific recovery cases only, not for fixing failed upgrades; it can orphan
workloads.

```mermaid
flowchart LR
    A["vCenter file-based<br/>backup (+ Supervisor)"] --> B["Velero: pods,<br/>cluster workloads"] --> C["NSX Manager<br/>backup"]
```

## What Backs Up What

| Scenario | Tool |
|---|---|
| Supervisor control plane | vCenter file-based backup with Supervisor state included; restore from Workload Management |
| vSphere Pods | Velero Plugin for vSphere, installed on the Supervisor |
| VKS clusters and workloads | vCenter file-based backup for the cluster; Velero for its workloads |
| vCenter configuration | vCenter file-based backup and restore |
| NSX load balancer and ingress | NSX Manager backup |

Restoring vCenter doesn't restore the Supervisors; that's a separate workflow.

## When to Back Up

| Supervisor state | Back up? |
|---|---|
| Running after enabling or upgrading | Yes |
| Error | No; the backup may be unusable |
| Being upgraded | No; the backup may be inconsistent |

## Verify

- Recent vCenter backups include Supervisor state, and Velero backups complete for the namespaces you protect

---

## See also

- [Tanzu — Procedures](../procedures/)
- [Virtualization Vmware Tanzu — Common Issues](../../troubleshooting/common-issues/)
- [Tanzu — Health Checks](../health-checks/)
