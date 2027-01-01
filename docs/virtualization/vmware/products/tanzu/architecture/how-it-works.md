---
description: "How vSphere Supervisor works: Supervisor, vSphere Namespaces, VKS clusters with ClusterClass, vSphere Pods, VMs and Supervisor Services, from Broadcom's documentation."
tags:
  - architecture
  - tanzu
  - vmware

---
# Tanzu — How It Works

<div class="kb-summary">
How vSphere Supervisor works: enabling Workload Management turns a vSphere cluster into a Supervisor with its own Kubernetes control plane; administrators create vSphere Namespaces with resources, storage and permissions; developers then create VKS clusters, vSphere Pods and VMs in them.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Components

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "vSphere admin:\nenable Supervisor"
n_b: "Create vSphere\nNamespace"
n_c: "Developer: kubectl\nvsphere login"
n_d: "Create Cluster\n(v1beta1)"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

| Part | What it is |
|---|---|
| Supervisor | A vSphere cluster (or three, as zones) with a Kubernetes control plane of three VMs |
| vSphere Namespace | Where workloads run, with CPU, memory and storage limits, VM classes and user permissions |
| VKS cluster | A Kubernetes cluster built by vSphere Kubernetes Service (formerly TKG Service) with the Cluster API |
| vSphere Pod | A pod that runs directly on ESXi hosts |
| VM Service | Virtual machines declared with Kubernetes objects |
| Supervisor Services | Add-ons installed on the Supervisor; from vSphere 8.0 Update 3, VKS itself is one |

## Cluster APIs

Create clusters with the Cluster API **v1beta1** `Cluster` object and a ClusterClass. The older
`TanzuKubernetesCluster` (v1alpha3) API is being retired; Broadcom's VCF 9.0 VKS documentation states it isn't supported from
VKS 3.7, and some features (for example cluster access by FQDN) support only v1beta1.

---

## See also

- [Tanzu — Design Standards](../design-standards/)
- [Tanzu — Deploy](../../deploy/)
- [Tanzu — Integrations](../integrations/)
