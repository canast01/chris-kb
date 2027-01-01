---
description: "Deploying vSphere Supervisor: prerequisites, storage policies, networking, the Workload Management wizard and licensing, from Broadcom's documentation."
tags:
  - deployment
  - tanzu
  - vmware
search:
  boost: 1.5

---
# Tanzu — Deploy

<div class="kb-summary">
Enabling vSphere Supervisor following Broadcom's guide: prepare a cluster with HA, fully automated DRS and shared storage, create storage policies, set up NSX or VDS with a load balancer, then run Workload Management > Get Started to deploy a one-zone or three-zone Supervisor and assign a licence.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system.

- A vSphere cluster that meets the [design standards](../architecture/design-standards.md): HA on, DRS fully automated,
  shared storage, and **Modify cluster-wide configuration** permission for your account.
- Storage policies for control plane VMs and workloads.
- A networking stack ready: NSX, or a vSphere Distributed Switch with Avi or HAProxy
  ([Networking](../architecture/ports.md)).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Cluster: HA, DRS,\nshared storage"
n_b: "Storage policies"
n_c: "NSX or VDS +\nload balancer"
n_d: "Workload Management\n> Get Started"
n_e: "Licence"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Steps

1. In the vSphere Client, open **Workload Management** and click **Get Started**.
2. Select the vCenter Server and networking stack.
3. Choose **Cluster Deployment** (one zone) and a compatible cluster, or three vSphere Zones.
4. Select the storage policy for the control plane VMs.
5. Enter the load balancer settings, the management network (a block of 5 consecutive IP addresses) and the
   workload network.
6. Choose the control plane size (it can be scaled up later, never down), review and finish.
7. Assign a licence to the Supervisor.

## Verify

- The Supervisor shows as running in Workload Management, and you can sign in with `kubectl vsphere login`
  ([CLI Reference](../operations/cli-reference.md))

---

## See also

- [Tanzu — How It Works](../architecture/how-it-works/)
- [Tanzu — Health Checks](../operations/health-checks/)
- [Virtualization Vmware Tanzu — Common Issues](../troubleshooting/common-issues/)
