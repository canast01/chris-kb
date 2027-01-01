---
description: "vSphere Supervisor access control: Can view, Can edit and Owner roles, cluster-admin role bindings and vSphere permissions, from Broadcom's documentation."
tags:
  - security
  - tanzu
  - vmware

---
# Tanzu — Access Control

<div class="kb-summary">
Access control in vSphere Supervisor: vSphere Namespaces have three roles (Can view, Can edit, Owner) for SSO users and groups; Can edit also binds the user to cluster-admin on every VKS cluster in the namespace, and Administrators can edit all namespaces.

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
n_g: "SSO user or group"
n_r: "Namespace role"
n_c: "RoleBinding on\neach cluster"
n_g -> n_r
n_r -> n_c
```

## Namespace Roles

| Role | Allows |
|---|---|
| Can view | Sign in and list workloads (vSphere Pods, clusters, VMs) in the namespace |
| Can edit | Create, read, update and delete vSphere Pods, clusters and VMs; bound to `cluster-admin` on each VKS cluster |
| Owner | Deploy and administer workloads, share the namespace (assign view, edit or owner), and create or delete more namespaces with kubectl |

- Members of the vCenter Administrators group can edit all namespaces on the Supervisor.
- See the bindings with `kubectl get rolebinding -n <namespace>`.
- Deploying a Supervisor needs **Modify cluster-wide configuration** on the vSphere cluster.

---

## See also

- [Tanzu — Authentication](../authentication/)
- [Tanzu — Hardening](../hardening/)
