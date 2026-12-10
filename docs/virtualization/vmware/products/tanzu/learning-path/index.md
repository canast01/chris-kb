---
description: "vSphere Supervisor learning path: reading order through architecture, deployment, operations, security and troubleshooting pages."
tags:
  - learning-path
  - tanzu
  - vmware

---
# Tanzu — Learning Path

<div class="kb-summary">
Recommended reading order for vSphere Supervisor and VKS: concepts and design, deployment, signing in and creating clusters, updates and backups, security and troubleshooting.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Reading Order

<!-- b1-tz -->
```mermaid
flowchart LR
    A["Architecture"] --> D["Deploy"] --> O["Operations"] --> S["Security"] --> T["Troubleshoot"]
```

1. [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md) and
   [Networking and Ports](../architecture/ports.md).
2. [Deploy](../deploy/index.md).
3. [CLI Reference](../operations/cli-reference.md), [Procedures](../operations/procedures.md),
   [Health Checks](../operations/health-checks.md), [Install and Upgrade](../operations/install-upgrade.md) and
   [Backup and Restore](../operations/backup-restore.md).
4. [Security](../security/index.md).
5. [Troubleshooting](../troubleshooting/index.md).

Broadcom's [vSphere Supervisor 8.0 documentation](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere-supervisor/8-0.html)
is free on TechDocs.

---

## See also

- [Tanzu — Deploy](../deploy/)
- [Tanzu — Procedures](../operations/procedures/)
- [Tanzu — Common Issues](../troubleshooting/common-issues/)
