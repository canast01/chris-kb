---
description: "vSphere Supervisor diagnostics: wcpsvc.log, Cluster API controller logs and Export Logs support bundles, from Broadcom's documentation."
tags:
  - tanzu
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Tanzu — Diagnostics

<div class="kb-summary">
Collecting diagnostics for vSphere Supervisor from Broadcom's guide: follow wcpsvc.log on vCenter, read the Cluster API controller logs on the Supervisor, and export a Supervisor support bundle from Workload Management (works even in error state).

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. Exporting logs needs the **Global > Diagnostics** privilege.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "wcpsvc.log\n(vCenter)"
n_b: "Cluster API\ncontrollers"
n_c: "Export Logs"
n_a -> n_b
n_b -> n_c
```

## Workload Management Log

SSH to vCenter as root, open the shell and run `tail -f /var/log/vmware/wcp/wcpsvc.log`.

## Cluster API Logs

Signed in to the Supervisor, `kubectl -n vmware-system-capw get deployments.apps` lists the controllers (capi-, capv-,
capw-). Each runs several replicas; find the leader and read its logs, for example with `kubectl logs <pod> -n
vmware-system-capw | grep -i error`.

## Support Bundle

**Workload Management > Supervisors**, select the Supervisor, **Export Logs**. It works even when the Supervisor is in
error or configuring.

---

## See also

- [Tanzu — Common Issues](../common-issues/)
- [Tanzu — Escalation](../escalation/)
