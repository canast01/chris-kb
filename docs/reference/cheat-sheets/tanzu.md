---
tags:
  - reference
  - vmware
  - tanzu
  - kubernetes
description: "kubectl commands to sign in to vSphere Supervisor and VKS clusters and to look at clusters and VMs."
---
# vSphere Kubernetes Cheat Sheet

<div class="kb-summary">
Sign in to vSphere Supervisor and look at Kubernetes clusters. The product was called Tanzu before.

*Applies to: VMware vSphere Supervisor 8.0 and vSphere Kubernetes Service (VKS)*
</div>

## Sign in

```bash
# To the Supervisor
kubectl vsphere login --server=supervisor.example.com --vsphere-username jo@example.com

# To a cluster
kubectl vsphere login --server=supervisor.example.com --vsphere-username jo@example.com \
  --tanzu-kubernetes-cluster-name cluster01 \
  --tanzu-kubernetes-cluster-namespace team-a

kubectl config get-contexts
kubectl config use-context cluster01
```

You get a question for the password. In vSphere 9, use the VCF CLI to sign in.

## On the Supervisor

| Command | What it shows |
|---|---|
| `kubectl get cluster -n team-a` | Clusters, and if they are ready |
| `kubectl describe cluster cluster01 -n team-a` | Conditions and events of one cluster |
| `kubectl get machines -n team-a` | The nodes as Supervisor sees them |
| `kubectl get tkr` | Kubernetes versions that you can use |
| `kubectl get virtualmachineclass` | VM sizes |

## In a cluster

| Command | What it shows |
|---|---|
| `kubectl get nodes -o wide` | Nodes, version and address |
| `kubectl get pods -A` | All pods |
| `kubectl get events -A --sort-by=.lastTimestamp` | Events, the latest at the end |
| `kubectl describe pod <pod> -n <namespace>` | Why a pod doesn't start |
| `kubectl logs <pod> -n <namespace> --previous` | Log of the container before it restarted |

!!! warning "Look at the context first"
    `kubectl config current-context` shows which cluster gets your next command.

!!! note "Tanzu Kubernetes Grid with its own management cluster"
    Version 2.5.4 is the [last release](https://techdocs.broadcom.com/us/en/vmware-tanzu/standalone-components/tanzu-kubernetes-grid/2-5/tkg/mgmt-release-notes.html). Broadcom tells customers to move to vSphere Supervisor and VKS. The `tanzu cluster` commands belong to that older product.

## See also

- [Command reference](../../virtualization/vmware/products/tanzu/operations/cli-reference.md)
- [Procedures](../../virtualization/vmware/products/tanzu/operations/procedures.md)
- [Health checks](../../virtualization/vmware/products/tanzu/operations/health-checks.md)
