---
description: "vSphere Supervisor escalation: what to gather, support bundles and Broadcom support cases, from Broadcom's documentation."
tags:
  - tanzu
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Tanzu — Escalation

<div class="kb-summary">
Escalating vSphere Supervisor problems: gather versions, the Supervisor support bundle and cluster details, then open a case with Broadcom support and upload the bundle.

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
n_a: "Versions"
n_b: "Export Logs bundle"
n_c: "Broadcom\nsupport case"
n_a -> n_b
n_b -> n_c
```

## Gather

- vCenter version, Supervisor Kubernetes version and VKS version
- The networking stack (NSX, or VDS with Avi or HAProxy)
- A support bundle from **Export Logs** ([Diagnostics](diagnostics.md)), plus NSX or Avi bundles for network problems
- Output of `kubectl get cluster` and `kubectl get machines` for affected namespaces

## Open the Case

Open a case with Broadcom support and upload the bundle as the case instructions describe.

## Don't

- Don't restore a Supervisor to fix a failed upgrade; it can orphan workloads.
- Don't back up a Supervisor that's in error or being upgraded.

---

## See also

- [Tanzu — Diagnostics](../diagnostics/)
- [Tanzu — Common Issues](../common-issues/)
