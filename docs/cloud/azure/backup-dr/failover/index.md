---
tags:
  - azure
description: "Azure Site Recovery supports three types of failover: test failover (non-disruptive validation), planned failover (zero data loss), and unplanned failover..."
---
# Failover

<div class="kb-summary">
Azure Site Recovery supports three types of failover: test failover (non-disruptive validation), planned failover (zero data loss), and unplanned failover (best-effort, used during real incidents). All failovers move protected workloads to the recovery region.

*Applies to: Azure*
</div>

---

## Failover Decision Flow

```d2
direction: down

problem: "A change, upgrade or system has failed" {shape: rectangle}
stop: "Stop making changes\nRecord the errors and what's affected" {shape: rectangle}
protect: "Protect the current data, including anything\nnewer than the last backup or snapshot" {shape: rectangle}
sure: "Is the current data protected,\nand is the copy tested?" {shape: diamond}
help: "Don't roll back, restore or fail over\nGet help from the data owner and vendor" {shape: rectangle}
agree: "Have the incident lead, data owner and vendor\napproved a plan and a way to undo it?" {shape: diamond}
follow: "Follow the approved plan" {shape: rectangle}
check: "Check the app and its data with their owners\nKeep all copies until they agree" {shape: rectangle}

problem -> stop -> protect -> sure
sure -> help: "No or not sure"
help -> protect: "With their help"
sure -> agree: "Yes"
agree -> help: "No"
agree -> follow: "Yes"
follow -> check
```

*This is a general safety rule, not a vendor procedure. It doesn't show Azure's failover steps. The old diagram didn't check the recovery point or the recovered VM before committing the failover. Use Microsoft's guide for your exact setup.*

## Failover Types Compared

| Type | Data Loss | VM Shutdown | Use Case |
|---|---|---|---|
| Test Failover | None | No (production continues) | DR drills, compliance validation |
| Planned Failover | None | Yes (clean shutdown first) | Planned maintenance, region migration |
| Unplanned Failover | Possible | No (immediate cutover) | Real disaster, primary region failure |

---

## Pre-Failover Checks

```bash
# Check replication health before failover
az rest --method GET \
  --uri "https://management.azure.com/subscriptions/<sub-id>/resourceGroups/<dr-rg>/providers/Microsoft.RecoveryServices/vaults/<vault-name>/replicationProtectedItems?api-version=2022-10-01" \
  --query "value[].{Name:name, Health:properties.replicationHealth, RPO:properties.rpoInSeconds}" \
  --output table

# Confirm the vault is accessible
az backup vault show \
  --resource-group <dr-rg> \
  --name <vault-name> \
  --query "properties.provisioningState" --output tsv

# Verify target network exists in DR region
az network vnet show \
  --resource-group <dr-rg> \
  --name <target-vnet-name> \
  --query "provisioningState" --output tsv
```

---

## Test Failover

Test failover spins up a replica VM in an isolated network. Production replication is unaffected.

```bash
# Trigger test failover
az rest --method POST \
  --uri "https://management.azure.com/subscriptions/<sub-id>/resourceGroups/<dr-rg>/providers/Microsoft.RecoveryServices/vaults/<vault-name>/replicationFabrics/<source-fabric>/replicationProtectionContainers/<source-container>/replicationProtectedItems/<item-name>/testFailover?api-version=2022-10-01" \
  --body '{
    "properties": {
      "networkId": "<test-vnet-id>",
      "failoverDirection": "PrimaryToRecovery",
      "providerSpecificDetails": {"instanceType": "A2A"}
    }
  }'

# Monitor the test failover job
az rest --method GET \
  --uri "https://management.azure.com/subscriptions/<sub-id>/resourceGroups/<dr-rg>/providers/Microsoft.RecoveryServices/vaults/<vault-name>/replicationJobs?api-version=2022-10-01" \
  --query "value[?properties.jobType=='TestFailover'].{Name:name, State:properties.state}" \
  --output table

# Clean up test failover (mandatory after validation)
az rest --method POST \
  --uri "https://management.azure.com/subscriptions/<sub-id>/resourceGroups/<dr-rg>/providers/Microsoft.RecoveryServices/vaults/<vault-name>/replicationFabrics/<source-fabric>/replicationProtectionContainers/<source-container>/replicationProtectedItems/<item-name>/testFailoverCleanup?api-version=2022-10-01" \
  --body '{"properties": {"comments": "DR drill completed - clean up"}}'
```

---

## Planned Failover

Planned failover shuts down the source VM cleanly, synchronises all pending data, then brings up the target VM. Zero data loss guaranteed.

```bash
# Trigger planned failover
az rest --method POST \
  --uri "https://management.azure.com/subscriptions/<sub-id>/resourceGroups/<dr-rg>/providers/Microsoft.RecoveryServices/vaults/<vault-name>/replicationFabrics/<source-fabric>/replicationProtectionContainers/<source-container>/replicationProtectedItems/<item-name>/plannedFailover?api-version=2022-10-01" \
  --body '{
    "properties": {
      "failoverDirection": "PrimaryToRecovery",
      "providerSpecificDetails": {"instanceType": "A2A"}
    }
  }'
```

---

## Unplanned Failover

Used when the primary region is unavailable. Accept potential data loss of up to one RPO cycle.

```bash
# Trigger unplanned failover to latest recovery point
az rest --method POST \
  --uri "https://management.azure.com/subscriptions/<sub-id>/resourceGroups/<dr-rg>/providers/Microsoft.RecoveryServices/vaults/<vault-name>/replicationFabrics/<source-fabric>/replicationProtectionContainers/<source-container>/replicationProtectedItems/<item-name>/unplannedFailover?api-version=2022-10-01" \
  --body '{
    "properties": {
      "failoverDirection": "PrimaryToRecovery",
      "sourceSiteOperations": "NotRequired",
      "providerSpecificDetails": {
        "instanceType": "A2A",
        "recoveryPointId": "latest"
      }
    }
  }'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound : The Resource 'Microsoft.RecoveryServices/vaults/<vault-name>/replicationFabrics/<source-fabric>/replicationProtectionContainers/<source-container>/replicationProtectedItems/<item-name>' under resource group '<dr-rg>' was not found.` | Verify the subscription ID, resource group, vault name, fabric name, container name, and protected item name are correct using the vault's **Replicated items** page in the portal. |

---

## Recovery Plans

Recovery plans define the order in which VMs are failed over and allow pre/post scripts.

```bash
# List all recovery plans in the vault
az rest --method GET \
  --uri "https://management.azure.com/subscriptions/<sub-id>/resourceGroups/<dr-rg>/providers/Microsoft.RecoveryServices/vaults/<vault-name>/replicationRecoveryPlans?api-version=2022-10-01" \
  --query "value[].{Name:name, Groups:properties.groups}" \
  --output table

# Trigger a recovery plan failover
az rest --method POST \
  --uri "https://management.azure.com/subscriptions/<sub-id>/resourceGroups/<dr-rg>/providers/Microsoft.RecoveryServices/vaults/<vault-name>/replicationRecoveryPlans/<plan-name>/plannedFailover?api-version=2022-10-01" \
  --body '{"properties": {"failoverDirection": "PrimaryToRecovery", "providerSpecificDetails": [{"instanceType": "A2A"}]}}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound : The Resource 'Microsoft.RecoveryServices/vaults/<vault-name>/replicationRecoveryPlans/<plan-name>' under resource group '<dr-rg>' was not found.` | Verify the vault name, resource group, and recovery plan name are correct using `az backup vault list` and `az site-recovery recovery-plan list`. |

---

## Commit Failover

After a failover (planned or unplanned), commit to finalize the state and stop reverse delta sync.

```bash
# Commit failover for a protected item
az rest --method POST \
  --uri "https://management.azure.com/subscriptions/<sub-id>/resourceGroups/<dr-rg>/providers/Microsoft.RecoveryServices/vaults/<vault-name>/replicationFabrics/<source-fabric>/replicationProtectionContainers/<source-container>/replicationProtectedItems/<item-name>/failoverCommit?api-version=2022-10-01"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: (ResourceNotFound) The Resource 'Microsoft.RecoveryServices/vaults/<vault-name>/replicationFabrics/<source-fabric>/replicationProtectionContainers/<source-container>/replicationProtectedItems/<item-name>' under resource group '<dr-rg>' was not found.` | Verify the vault name, fabric name, container name, and protected item name are correct using the vault's **Replicated items** page in the portal. |

---

## Post-Failover Validation

```bash
# Confirm DR VM is running
az vm show \
  --resource-group <dr-rg> \
  --name <dr-vm-name> \
  --show-details \
  --query "powerState" --output tsv

# Check activity log for failover-related events
az monitor activity-log list \
  --resource-group <dr-rg> \
  --start-time $(date -u -d '2 hours ago' +%Y-%m-%dT%H:%M:%SZ) \
  --query "[].{Time:eventTimestamp, Op:operationName.value, Status:status.value}" \
  --output table
```
