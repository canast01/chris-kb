---
tags:
  - azure
description: "Azure Virtual Machine Scale Sets (VMSS) allow you to deploy and manage a group of identical, load-balanced VMs that can automatically scale in or out..."
---
# VM Scale Sets

<div class="kb-summary">
Azure Virtual Machine Scale Sets (VMSS) allow you to deploy and manage a group of identical, load-balanced VMs that can automatically scale in or out based on demand or a defined schedule.

*Applies to: Azure*
</div>

---

## VMSS Autoscale Flow

```d2
direction: down

m: "Azure Monitor metrics\nfor example CPU" {shape: rectangle}
e: "Autoscale checks the rules" {shape: rectangle}
q: "Which rule\nis met?" {shape: diamond}
o: "Add instances\nup to the maximum" {shape: rectangle}
i: "Remove instances\ndown to the minimum" {shape: rectangle}
s: "Keep the current number" {shape: rectangle}
w: "Wait for the cooldown" {shape: rectangle}

m -> e
e -> q
q -> o: "scale out"
q -> i: "scale in"
q -> s: "none"
o -> w
i -> w
w -> e
s -> e
```

## Core Concepts

| Concept | Description |
|---|---|
| Orchestration Mode | Uniform (identical VMs) or Flexible (mix of VMs, recommended for new deployments) |
| Upgrade Policy | Automatic, Rolling, or Manual — controls how instance updates are applied |
| Overprovision | Azure creates extra VMs temporarily to speed up scale-out, then deletes excess |
| Capacity | Current number of running instances |
| Autoscale | Rules-based or scheduled scaling |

---

## Creating a Scale Set

```bash
# Create a basic Linux scale set (Flexible orchestration, zone-spanning)
az vmss create \
  --resource-group <rg> \
  --name <vmss-name> \
  --image Ubuntu2204 \
  --vm-sku Standard_D2s_v3 \
  --instance-count 2 \
  --admin-username azureuser \
  --generate-ssh-keys \
  --orchestration-mode Flexible \
  --zones 1 2 3

# Create a Windows scale set with a load balancer
az vmss create \
  --resource-group <rg> \
  --name <vmss-name> \
  --image Win2022Datacenter \
  --vm-sku Standard_D2s_v3 \
  --instance-count 2 \
  --admin-username azureuser \
  --admin-password <password> \
  --orchestration-mode Uniform \
  --load-balancer <lb-name> \
  --backend-pool-name <pool-name>

# List all scale sets in a resource group
az vmss list \
  --resource-group <rg> \
  --output table
```

---

## Scaling Operations

```bash
# Manually scale out to 5 instances
az vmss scale \
  --resource-group <rg> \
  --name <vmss-name> \
  --new-capacity 5

# Scale in to 2 instances
az vmss scale \
  --resource-group <rg> \
  --name <vmss-name> \
  --new-capacity 2

# Show current capacity
az vmss show \
  --resource-group <rg> \
  --name <vmss-name> \
  --query "sku.{Capacity:capacity, Name:name, Tier:tier}" \
  --output table

# List all instances in the scale set
az vmss list-instances \
  --resource-group <rg> \
  --name <vmss-name> \
  --output table
```

---

## Autoscale Rules

```bash
# Enable autoscale with min 2, max 10, default 2 instances
az monitor autoscale create \
  --resource-group <rg> \
  --resource <vmss-resource-id> \
  --resource-type Microsoft.Compute/virtualMachineScaleSets \
  --name <autoscale-name> \
  --min-count 2 \
  --max-count 10 \
  --count 2

# Add a scale-out rule (CPU > 70% for 5 minutes — add 2 instances)
az monitor autoscale rule create \
  --resource-group <rg> \
  --autoscale-name <autoscale-name> \
  --condition "Percentage CPU > 70 avg 5m" \
  --scale out 2

# Add a scale-in rule (CPU < 30% for 10 minutes — remove 1 instance)
az monitor autoscale rule create \
  --resource-group <rg> \
  --autoscale-name <autoscale-name> \
  --condition "Percentage CPU < 30 avg 10m" \
  --scale in 1

# List autoscale settings
az monitor autoscale list \
  --resource-group <rg> \
  --output table
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound: The Resource 'Microsoft.Compute/virtualMachineScaleSets/<vmss-resource-id>' under resource group '<rg>' was not found.` | Verify the VMSS resource ID is correct and exists in the specified resource group using `az vmss list -g <rg> -o table`. |

---

## Upgrade Policies

| Policy | Behaviour |
|---|---|
| Automatic | Azure upgrades all instances immediately when the model changes |
| Rolling | Instances are updated in batches, maintains availability |
| Manual | Operator manually triggers upgrades per instance |

```bash
# Change upgrade policy to Rolling
az vmss update \
  --resource-group <rg> \
  --name <vmss-name> \
  --set upgradePolicy.mode=Rolling \
  --set upgradePolicy.rollingUpgradePolicy.maxBatchInstancePercent=20 \
  --set upgradePolicy.rollingUpgradePolicy.maxUnhealthyInstancePercent=20

# Manually upgrade specific instances
az vmss update-instances \
  --resource-group <rg> \
  --name <vmss-name> \
  --instance-ids 0 1 2
```

---

## Health Probes and Automatic Repairs

```bash
# Enable application health extension for automatic repair
az vmss extension set \
  --resource-group <rg> \
  --vmss-name <vmss-name> \
  --name ApplicationHealthLinux \
  --publisher Microsoft.ManagedServices \
  --version 1.0 \
  --settings '{"protocol": "http", "port": 80, "requestPath": "/health"}'

# Enable automatic repairs on the scale set
az vmss update \
  --resource-group <rg> \
  --name <vmss-name> \
  --enable-automatic-repairs true \
  --automatic-repairs-grace-period PT30M
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Extension with name ApplicationHealthLinux already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

---

## Instance Operations

```bash
# Restart a specific instance
az vmss restart \
  --resource-group <rg> \
  --name <vmss-name> \
  --instance-ids 0

# Deallocate a specific instance
az vmss deallocate \
  --resource-group <rg> \
  --name <vmss-name> \
  --instance-ids 1

# Delete a specific instance
az vmss delete-instances \
  --resource-group <rg> \
  --name <vmss-name> \
  --instance-ids 2

# Run a command on all instances in the set
az vmss run-command invoke \
  --resource-group <rg> \
  --name <vmss-name> \
  --command-id RunShellScript \
  --instance-id 0 \
  --scripts "systemctl status nginx"
```

---

## Scale Set Reference Table

| Setting | Uniform Mode | Flexible Mode |
|---|---|---|
| Identical VM config | Required | Optional |
| Max instances | 1000 (with placement groups) | 1000 |
| Mix VM sizes | No | Yes |
| Standalone VM support | No | Yes |
| Recommended for new workloads | No | Yes |
