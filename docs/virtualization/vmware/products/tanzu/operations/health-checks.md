---
description: "vSphere Supervisor health checks: Workload Management status, kubectl get cluster, machines, TKr list and Cluster API controller deployments, from Broadcom's documentation."
tags:
  - operations
  - tanzu
  - vmware

---
# Tanzu — Health Checks

<div class="kb-summary">
Health checks for vSphere Supervisor from Broadcom's guide: Supervisor status in Workload Management, available Kubernetes releases, VKS cluster readiness with kubectl get cluster, machine status, and the Cluster API controllers on the Supervisor.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. Earlier versions of this page used commands and expected output we couldn't find in Broadcom's
documents; they've been replaced. Sign in first ([CLI Reference](cli-reference.md)).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Workload Management:\nSupervisor Running"
n_b: "kubectl get cluster"
n_c: "kubectl get machines"
n_d: "Cluster API\ncontrollers"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Run This Routine

1. In the vSphere Client, **Workload Management > Supervisors**: every Supervisor is **Running** and the
   Namespaces > Updates tab shows a supported Kubernetes version.
2. On the Supervisor context, check clusters and machines in each vSphere Namespace:

```bash
kubectl get cluster -n <namespace>
kubectl get machines -n <namespace>
kubectl get tkr
kubectl -n vmware-system-capw get deployments.apps
```

```text title="What to look for"
Clusters READY True. Machines Running. kubectl get tkr lists the Kubernetes releases you expect. In
vmware-system-capw, the capi-, capv- and capw- controller deployments show all replicas ready (for example 2/2).
```

## Verify

- Supervisor Running, every cluster READY, and no controller deployment short of replicas

---

## See also

- [Virtualization Vmware Tanzu — Common Issues](../../troubleshooting/common-issues/)
- [Tanzu — Procedures](../procedures/)
- [Tanzu — CLI Reference](../cli-reference/)
