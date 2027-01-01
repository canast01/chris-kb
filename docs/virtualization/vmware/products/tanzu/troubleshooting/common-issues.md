---
description: "vSphere Supervisor common issues: configuring state, certificate errors, cluster readiness and content library conflicts, from Broadcom's documentation."
tags:
  - tanzu
  - troubleshooting
  - vmware
search:
  boost: 1.5
---
# Tanzu — Common Issues

<div class="kb-summary">
Common vSphere Supervisor problems and first checks from Broadcom's guide: Supervisor stuck configuring, login certificate errors, clusters not becoming ready, and duplicate release images in several content libraries.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_c: "First check"
n_f: "Fix"
n_s -> n_c
n_c -> n_f
```

| Symptom | First check |
|---|---|
| Supervisor stuck configuring | Follow `/var/log/vmware/wcp/wcpsvc.log` on vCenter for the failing step |
| `kubectl vsphere login` certificate error | Install the vCenter root CA on the client or replace the endpoint certificate ([Encryption](../security/encryption.md)) |
| Cluster READY stays False | `kubectl get machines -n <namespace>`, then the logs of the leading Cluster API controller in `vmware-system-capw` |
| Cluster create denied by the release resolver | The same image is in several content libraries; add `run.tanzu.vmware.com/resolve-os-image: content-library=<cl-name>` to the cluster |

---

## See also

- [Tanzu — Diagnostics](../diagnostics/)
- [Tanzu — Escalation](../escalation/)
- [Tanzu — Health Checks](../../operations/health-checks/)
