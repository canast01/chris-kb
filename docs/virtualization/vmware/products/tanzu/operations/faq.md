---
description: "vSphere Supervisor FAQ: Tanzu naming, v1beta1 versus v1alpha3, kubectl login, control plane size, backups and VCF 9, from Broadcom's documentation."
tags:
  - tanzu
  - faq
  - operations

---
# Tanzu — FAQ

<div class="kb-summary">
Answers to common vSphere Supervisor and VKS questions from Broadcom's documentation: naming, cluster APIs, sign-in, sizing, backups and vSphere 9.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## General

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_q: "Question"
n_f: "This FAQ"
n_g: "Broadcom documentation"
n_q -> n_f
n_f -> n_g
```

### What happened to "vSphere with Tanzu"?

It's now vSphere Supervisor, and TKG Service is now vSphere Kubernetes Service (VKS). From vSphere 9 it's only
available as part of VCF and vSphere Foundation.

### Which cluster API should I use?

The Cluster API v1beta1 `Cluster` with a ClusterClass. TanzuKubernetesCluster v1alpha3 is being retired.

## Operations

### How do I sign in?

`kubectl vsphere login --server=<address> --vsphere-username <user>`, adding the cluster name and namespace flags for a
VKS cluster.

### Can I shrink the control plane?

No. The control plane size can only be scaled up.

### Does a vCenter backup protect the Supervisor?

From 8.0 Update 3 you can include Supervisor state in vCenter file-based backups; workloads need Velero.
