---
description: "vSphere Supervisor networking: VDS with Avi or HAProxy, NSX, management and workload networks, and where to find port tables, from Broadcom's documentation."
tags:
  - tanzu
  - tkg
  - kubernetes
  - networking
  - firewall
  - ports
  - vsphere

---
# Tanzu — Networking and Ports

<div class="kb-summary">
Networking for vSphere Supervisor from Broadcom's guide: choose VDS networking with the Avi or HAProxy load balancer, or NSX (optionally with Avi); plan management and workload networks; check the port tables in the requirements for your topology, where HTTPS 443 connects the load balancer controller, vCenter, ESXi and NSX.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Networking Stacks

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. The port tables differ by topology; use the requirements page for yours.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Supervisor"
n_v: "VDS + Avi or HAProxy"
n_n: "NSX (+ optional Avi)"
n_s -> n_v
n_s -> n_n
```

| Option | Load balancer |
|---|---|
| VDS networking | Avi Load Balancer or HAProxy |
| NSX | NSX load balancer, or Avi with NSX |

## Networks to Plan

- A management network with a block of 5 consecutive static IP addresses for the Supervisor control plane VMs.
- One or more workload networks (VDS) or NSX segments for namespaces.
- Pod and service CIDRs for VKS clusters that don't overlap with Supervisor networks.

## Ports

Broadcom lists ports per topology in the Supervisor requirements (for example, the Avi controller reaches vCenter,
ESXi and NSX Manager on TCP 443, and the control plane's Avi operator reaches the controller on TCP 443).

---

## See also

- [Tanzu — Architecture](../how-it-works/)
- [Tanzu — Deploy](../../deploy/)
- [NSX — Ports](../../nsx/architecture/ports.md)
- [OpenShift — Ports](../../../../openshift/architecture/ports.md)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
