---
description: "vSphere Supervisor security overview: authentication, namespace roles, certificates and hardening, from Broadcom's documentation."
tags:
  - security
  - tanzu
  - vmware

---
# Tanzu — Security

<div class="kb-summary">
Security for vSphere Supervisor: vCenter Single Sign-On or an external identity provider for sign-in, namespace roles (Can view, Can edit, Owner), trusted certificates for secure kubectl login, and a CA-signed certificate on the Supervisor API endpoint.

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
n_u: "User"
n_a: "vCenter SSO or\nexternal IdP"
n_r: "Namespace role"
n_w: "Clusters, pods, VMs"
n_u -> n_a
n_a -> n_r
n_r -> n_w
```

## Pages

- [Authentication](authentication.md): SSO, kubectl login and external identity providers
- [Access Control](access-control.md): namespace roles
- [Encryption](encryption.md): certificates for the Supervisor API endpoint and secure login
- [Hardening](hardening.md): checklist
