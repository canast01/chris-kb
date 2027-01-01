---
description: "vSphere Supervisor commands: kubectl vsphere login flags, contexts, kubectl get cluster, machines, tkr and virtualmachineclass, and wcpsvc.log, from Broadcom's documentation."
tags:
  - operations
  - tanzu
  - vmware

---
# Tanzu — CLI Reference

<div class="kb-summary">
Commands Broadcom documents for vSphere Supervisor 8.0: kubectl vsphere login with --vsphere-username for the Supervisor and VKS clusters, kubectl config use-context, and kubectl get commands for clusters, machines, releases and VM classes.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. Download the Kubernetes CLI Tools for vSphere (kubectl and the vSphere Plugin for kubectl) from the
Supervisor's control plane address. Earlier versions of this page used a `--username` flag; Broadcom's flag is
`--vsphere-username`.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_l: "kubectl vsphere login"
n_c: "kubectl config\nuse-context"
n_g: "kubectl get ..."
n_l -> n_c
n_c -> n_g
```

## Sign In

| Command | Use |
|---|---|
| `kubectl vsphere login --server=<supervisor-ip-or-fqdn> --vsphere-username <sso-user>` | Sign in to the Supervisor |
| `... --tanzu-kubernetes-cluster-name <cluster> --tanzu-kubernetes-cluster-namespace <namespace>` | Add these to sign in to a VKS cluster |
| `kubectl config use-context <context>` | Switch to a namespace or cluster context |

The command prompts for the password and writes a token to your kubeconfig.

## Inspect

| Command | Shows |
|---|---|
| `kubectl get cluster -n <namespace>` | v1beta1 clusters and READY state |
| `kubectl get machines -n <namespace>` | Cluster nodes |
| `kubectl get tkr` | Kubernetes releases available |
| `kubectl get virtualmachineclass` | VM classes bound to the namespace |
| `kubectl -n vmware-system-capw get deployments.apps` | Cluster API controllers on the Supervisor |

## vCenter

As root in the vCenter shell, `tail -f /var/log/vmware/wcp/wcpsvc.log` follows the Workload Management service log.

From vSphere 9, Broadcom documents the VCF CLI for sign-in; these pages cover 8.0.

---

## See also

- [Tanzu — Procedures](../procedures/)
- [Tanzu — Scripts](../scripts/)
- [Tanzu — Health Checks](../health-checks/)
