---
description: "vSphere Supervisor troubleshooting overview: status, logs, support bundles and escalation, from Broadcom's documentation."
tags:
  - tanzu
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Tanzu — Troubleshooting

<div class="kb-summary">
Troubleshooting vSphere Supervisor: check status in Workload Management, follow wcpsvc.log on vCenter, check the Cluster API controllers on the Supervisor, export a support bundle, and open a case with Broadcom.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    A["Workload Management<br/>status"] --> B["wcpsvc.log"] --> C["Cluster API logs"] --> D["Export Logs"]
```

## Pages

- [Common Issues](common-issues.md): symptoms and first checks
- [Diagnostics](diagnostics.md): logs and support bundles
- [Escalation](escalation.md): what to gather for Broadcom support
- [Known Issues](known-issues.md): documented problems and workarounds
