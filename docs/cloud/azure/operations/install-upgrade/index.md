---
tags:
  - azure
  - operations
description: "Azure updates: Azure Update Manager with a schedule, an assessment and a one-time installation, AKS upgrades step by step, and updating the Azure CLI."
---
# Azure — Install & Upgrade

<div class="kb-summary">
Microsoft updates the platform. The operating system in your VMs, the Kubernetes version and your tools are your job.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

t: "Test servers"
w: "One week"
p1: "Production,\nfirst half"
p2: "Production,\nsecond half"

t -> w -> p1 -> p2
```

## Before you begin

- A backup of the last 24 hours exists.
- Never update both servers of a pair in the same window.
- Somebody can test the application afterwards.

## Update servers

**Azure Update Manager** replaces the old *Update Management* of Azure Automation. It needs no agent of its own.

```bash
# What's missing? Changes nothing
az vm assess-patches --resource-group <rg> --name <vm>

# Install once, now
az vm install-patches --resource-group <rg> --name <vm> --maximum-duration PT2H --reboot-setting IfRequired \
  --classifications-to-include-linux Critical Security
```

For Windows: `--classifications-to-include-win Critical Security`.

**On a schedule:**

1. At each VM, set *Patch orchestration* to **Customer Managed Schedules**. Without it, the schedule does nothing.
2. **Azure Update Manager** → **Maintenance configurations** → **Create**, scope **Guest**.
3. Select servers by a **tag** (*dynamic scope*), for example `patch=group1`. Then new servers join on their own.
4. Window: at least 1 hour 30 minutes. If time runs out, the rest is left out until next time.

| Group | When |
|---|---|
| Test | 1 day after Microsoft's patch day (second Tuesday) |
| Production, first half | 1 week later |
| Production, second half | 2 days after that |

## Upgrade Kubernetes (AKS)

You can't skip a minor version, and each is supported for about a year. So plan it **two to three times a year**.

```bash
az aks get-upgrades --resource-group <rg> --name <cluster> --output table

# 1. Only the control plane
az aks upgrade --resource-group <rg> --name <cluster> --kubernetes-version <version> --control-plane-only

# 2. Then each node pool
az aks nodepool upgrade --resource-group <rg> --cluster-name <cluster> --name <pool> --kubernetes-version <version> --max-surge 33%
```

- **There's no way back** to the old version. Test in a second cluster first.
- Before that, look for removed interfaces: in the portal **Diagnose and solve problems** → **Create, Upgrade, Delete and Scale**.
- If the upgrade hangs, it's usually a *PodDisruptionBudget* that allows no pod to be moved: `kubectl get pdb --all-namespaces`.
- The subnet needs free addresses for the extra nodes.

## Tools

```bash
az version
az upgrade
az bicep upgrade
```

In pipelines, set a fixed version, and update it in a change of its own.

## Verify

```bash
az vm get-instance-view --resource-group <rg> --name <vm> --query "instanceView.patchStatus.lastPatchInstallationSummary.{state:status, failed:failedPatchCount, rest:pendingPatchCount}" --output table
kubectl get nodes
```

Expected: `Succeeded`, 0 failed; all nodes `Ready` with the new version. Then test the application.

## Sources

- [Update Manager](https://learn.microsoft.com/azure/update-manager/overview)
- [Requirements for schedules](https://learn.microsoft.com/azure/update-manager/prerequsite-for-schedule-patching)
- [Upgrade AKS](https://learn.microsoft.com/azure/aks/upgrade-aks-cluster)
- [AKS versions](https://learn.microsoft.com/azure/aks/supported-kubernetes-versions)

## See also

- [Azure — Release Notes](../../release-notes.md)
- [Azure — Procedures](../procedures/index.md)
