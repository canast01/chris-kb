---
description: "vSphere Supervisor hardening: certificates, roles, supported versions, backups and namespace limits, from Broadcom's documentation."
tags:
  - security
  - tanzu
  - vmware

---
# Tanzu — Hardening

<div class="kb-summary">
Hardening vSphere Supervisor based on Broadcom's guide: trusted certificates without skipping TLS checks, least-privilege namespace roles, supported Kubernetes versions, backups taken in healthy states, and limits on namespaces.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. Earlier versions of this page had settings we couldn't find in Broadcom's documents; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Trusted certs"
n_b: "Least-privilege\nroles"
n_c: "Supported versions"
n_d: "Backups, limits"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Checklist

1. Replace the Supervisor endpoint certificate with a CA-signed one; never use `--insecure-skip-tls-verify`.
2. Give Can view by default; Can edit means cluster-admin on every cluster in the namespace.
3. Keep Supervisors on a supported Kubernetes version (each lasts at least 12 months) and update the kubectl plugin.
4. Set CPU, memory and storage limits on namespaces.
5. Back up only when the Supervisor is Running, and protect NSX with its own backup.

---

## See also

- [Tanzu — Access Control](../access-control/)
- [Tanzu — Authentication](../authentication/)
- [Tanzu — Health Checks](../../operations/health-checks/)
