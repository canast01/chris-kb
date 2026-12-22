---
tags:
  - azure
  - cli
  - kubernetes
description: "Azure CLI commands for AKS: status, access with Entra ID, scaling node pools, upgrading the control plane and nodes step by step, and errors."
---
# Azure CLI — AKS

<div class="kb-summary">
Manage Kubernetes clusters in Azure: access, node pools and upgrades. Microsoft runs the control plane, and you decide when the versions change.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

c: "1. Check versions\nand quota"
p: "2. Control plane"
t: "3. Test node pool"
o: "4. Other node pools"
v: "5. Check apps"

c -> p -> t -> o -> v
```

## Look

```bash
az aks list --query "[].{name:name, group:resourceGroup, version:currentKubernetesVersion, state:powerState.code, result:provisioningState}" --output table
az aks nodepool list --resource-group <rg> --cluster-name <cluster> \
  --query "[].{name:name, mode:mode, count:count, auto:enableAutoScaling, min:minCount, max:maxCount, version:currentOrchestratorVersion, image:nodeImageVersion}" --output table
```

## Access

```bash
az aks get-credentials --resource-group <rg> --name <cluster>
kubelogin convert-kubeconfig -l azurecli     # clusters with Entra ID
kubectl config current-context
kubectl get nodes
```

**Don't use `--admin`** for daily work. It goes around your sign-in and all roles, and the log doesn't show who it was. You can turn it off with `az aks update --disable-local-accounts` if the cluster uses Entra ID.

If the cluster is private and you have no network connection:

```bash
az aks command invoke --resource-group <rg> --name <cluster> --command "kubectl get pods -A"
```

## Scale

```bash
az aks nodepool scale --resource-group <rg> --cluster-name <cluster> --name <pool> --node-count 5

az aks nodepool update --resource-group <rg> --cluster-name <cluster> --name <pool> \
  --enable-cluster-autoscaler --min-count 3 --max-count 10
```

With the autoscaler on, manual scaling doesn't work. Change `--min-count` and `--max-count` with `--update-cluster-autoscaler`.

## Upgrade

**Before:**

- Read the [release notes](https://github.com/Azure/AKS/releases) and look for removed Kubernetes APIs.
- Check that the quota has space for additional nodes, and the subnet for additional addresses.
- Look for PodDisruptionBudgets that allow no pod to be away: `kubectl get pdb -A`. They block the upgrade.
- Back up the applications with their volumes. **There's no way back to the old version.**

```bash
az aks get-upgrades --resource-group <rg> --name <cluster> --output table

# 1. Control plane
az aks upgrade --resource-group <rg> --name <cluster> --kubernetes-version <version> --control-plane-only

# 2. One node pool, then check, then the next
az aks nodepool upgrade --resource-group <rg> --cluster-name <cluster> --name <pool> --kubernetes-version <version>

# 3. Check
az aks nodepool list --resource-group <rg> --cluster-name <cluster> --query "[].{name:name, version:currentOrchestratorVersion, result:provisioningState}" --output table
kubectl get nodes
kubectl get pods -A --field-selector=status.phase!=Running,status.phase!=Succeeded
```

- The control plane goes first, one minor version at a time.
- `az aks upgrade` **without** `--control-plane-only` upgrades all node pools too.
- `--control-plane-only` doesn't work if automatic cluster upgrades are on.

By default, one additional node at a time replaces the old ones. For large pools, Microsoft recommends a third: `az aks nodepool update … --max-surge 33%`.

**Security updates for the nodes** come with a new image, without a new Kubernetes version:

```bash
az aks nodepool upgrade --resource-group <rg> --cluster-name <cluster> --name <pool> --node-image-only
```

Better, let AKS do it in a planned maintenance window: `--node-os-upgrade-channel NodeImage`, and `az aks maintenanceconfiguration --help`.

## Common errors

| Problem | Cause | Solution |
|---|---|---|
| `PodDrainFailure` | A PodDisruptionBudget blocks | Change it with the owner of the application |
| `QuotaExceeded` | No space for the additional node | Ask for more, or a smaller surge |
| `SubnetIsFull` | No free addresses | Smaller surge, or a pool in another subnet |
| `K8sVersionNotSupported` | The version is no longer offered | `az aks get-versions --location <region> --output table` |
| `Forbidden` in kubectl | Role missing | Role "Azure Kubernetes Service RBAC Reader" or Writer |
| Cluster is in state `Failed` | The last change stopped halfway | Read the activity log. Solve the cause, then start the same change again |

**Don't delete a node pool** to solve an error. Data on local disks would be lost.

## Sources

- [Upgrade the control plane](https://learn.microsoft.com/azure/aks/upgrade-aks-control-plane)
- [Rolling upgrades of node pools](https://learn.microsoft.com/azure/aks/upgrade-aks-node-pools-rolling)
- [Upgrade node images](https://learn.microsoft.com/azure/aks/upgrade-node-image)

## See also

- [Azure Compute](../../compute/index.md)
- [Azure CLI Reference](../index.md)
