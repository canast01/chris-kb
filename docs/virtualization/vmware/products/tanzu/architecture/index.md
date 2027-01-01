---
description: "vSphere Supervisor architecture: control plane, zones, namespaces, networking, storage and VKS clusters, from Broadcom's documentation."
tags:
  - architecture
  - tanzu
  - vmware

---
# Tanzu — Architecture

<div class="kb-summary">
How vSphere Supervisor is built: control plane VMs on a vSphere cluster (one zone or three), vSphere Namespaces that hold workloads, a networking stack (VDS or NSX) with a load balancer, storage policies for persistent volumes, and VKS clusters built with the Cluster API.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Overview

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_vc: "vCenter\n(Workload Management)"
n_sv: "Supervisor control\nplane VMs"
n_ns: "vSphere Namespaces"
n_k: "VKS clusters"
n_p: "vSphere Pods, VMs"
n_vc -> n_sv
n_sv -> n_ns
n_ns -> n_k
n_ns -> n_p
```

- [How It Works](how-it-works.md): Supervisor, namespaces and clusters
- [Design Standards](design-standards.md): zones, cluster sizes and control plane sizes
- [Ports](ports.md): networking and load balancer options
- [Integrations](integrations.md): NSX, Avi, HAProxy, Velero and Tanzu Mission Control
