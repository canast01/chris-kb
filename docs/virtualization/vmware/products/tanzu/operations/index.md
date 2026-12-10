---
description: "vSphere Supervisor operations: kubectl sign-in, namespaces, clusters, health, updates and backups, from Broadcom's documentation."
tags:
  - operations
  - tanzu
  - vmware

---
# Tanzu — Operations

<div class="kb-summary">
Running vSphere Supervisor day to day: signing in with kubectl, creating namespaces and VKS clusters, checking health, updating the Supervisor through vCenter, and backing up with vCenter file-based backup and Velero.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. Supervisor tasks are in the vSphere Client under **Workload Management**; cluster tasks use `kubectl`.

```mermaid
flowchart LR
    A["kubectl vsphere<br/>login"] --> B["Namespaces,<br/>clusters"] --> C["Health"] --> D["Updates,<br/>backups"]
```

## Pages

- [Health Checks](health-checks.md), [Procedures](procedures.md), [Backup and Restore](backup-restore.md)
- [Install and Upgrade](install-upgrade.md), [CLI Reference](cli-reference.md), [Scripts](scripts.md), [FAQ](faq.md)
