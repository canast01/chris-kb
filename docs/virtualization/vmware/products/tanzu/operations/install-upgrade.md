---
description: "vSphere Supervisor updates: vCenter upgrade, Supervisor Kubernetes versions, the Updates tab, VKS as a Supervisor Service and rolling updates, from Broadcom's documentation."
tags:
  - operations
  - tanzu
  - vmware

---
# Tanzu — Install and Upgrade

<div class="kb-summary">
Updating vSphere Supervisor following Broadcom's guide: each vCenter release brings three Supervisor Kubernetes versions (supported for at least 12 months); upgrade vCenter, then update each Supervisor in Workload Management > Namespaces > Updates, keeping VKS cluster releases compatible.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system.

- Check supported Kubernetes versions and upgrade paths in the release notes.
- Every VKS cluster must run a Kubernetes release compatible with the new Supervisor version.
- Updating a Supervisor can start a rolling update of its VKS clusters.
- A Supervisor with Tiny control plane VMs should be scaled to Small first (see [Known Issues](../troubleshooting/known-issues.md)).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Check release\nnotes"
n_b: "Upgrade vCenter"
n_c: "Workload Management >\nNamespaces > Updates"
n_d: "Update VKS\nservice, clusters"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Install

See [Deploy](../deploy/index.md).

## Update the Supervisor

1. Upgrade vCenter to the version that brings the Supervisor Kubernetes version you need. Each vCenter release
   includes three versions: the newest and two earlier ones.
2. In the vSphere Client, **Workload Management > Namespaces > Updates**, select the Supervisors and apply the update.
3. From vSphere 8.0 Update 3, VKS is a Supervisor Service updated separately: **Workload Management > Services**,
   select it, **Actions > Install on Supervisors**, pick the version and Supervisor, and confirm compatibility.
4. Update the vSphere Plugin for kubectl after the Supervisor update.

## Verify

- Supervisors show the new version and Running, and every cluster stays READY

---

## See also

- [Tanzu — Health Checks](../health-checks/)
- [Virtualization Vmware Tanzu — Common Issues](../../troubleshooting/common-issues/)
- [Tanzu — Procedures](../procedures/)
