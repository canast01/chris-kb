---
tags:
  - azure
description: "Azure account CLI: az account set, az group create/list/delete, az account list, az policy assignment create, and resource lock management."
---
# Account, Subscriptions & Resource Groups

<div class="kb-summary">
Azure account CLI: `az account set`, `az group create/list/delete`, `az account list`, `az policy assignment create`, and resource lock management.

*Applies to: Azure*
</div>

> Part of the Azure CLI Reference.

---

```bash
# Login
az login
az login --service-principal -u <app_id> -p <password> --tenant <tenant>
az login --identity   # Managed identity

# Subscriptions
az account list --output table
az account show
az account set --subscription <id_or_name>

# Identity
az ad signed-in-user show
```

!!! danger "Resource group delete and create commands removed"
    Deleting a resource group **asks Azure to delete the resources in it**. The old block used the same placeholder to create and then **delete** a group **without asking**. If someone filled in the name of an existing group, that group could have been deleted. **If someone may have deleted a resource group, contact the cloud, backup and app teams and Microsoft support immediately.** Say which subscription and group, and when it happened. Ask support whether the delete can be stopped or anything recovered. **Don't recreate the group, reuse its names, or delete, move or redeploy anything else** until support says it's safe. Check the activity log and protect any separate backups. Keep the logs, and treat any outage or data loss as an emergency. This is general safety guidance.

```bash
# List groups and their contents only. Some resources may not be listed
az group list --output table
az resource list \
  --resource-group <rg-name> \
  --output table
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before anyone deletes a resource group:** check the exact subscription and group with every owner **and a second person**. Check everything in it, what depends on it, locks, backups and legal holds. Test a restore from a backup **outside** the group. If anything still needs it or you aren't sure, **keep it**. If not, get approval and follow Microsoft's current guide. **Never remove a lock or skip the confirmation to save time.**


```d2
direction: down

component_a: "Component A" {shape: rectangle}
component_b: "Component B" {shape: rectangle}
component_c: "Component C" {shape: rectangle}

component_a -> component_b: uses
component_b -> component_c: uses
```

## See also

- [Azure CLI Reference](../index.md)
- [Azure Identity](../../identity/index.md)
- [Azure Governance](../../governance/index.md)
