---
tags:
  - azure
  - cli
description: "Azure CLI commands to sign in, switch subscriptions, list and create resource groups, protect them with locks, and delete a group safely."
---
# Account, Subscriptions & Resource Groups

<div class="kb-summary">
Sign in, choose the right subscription, and look at resource groups. Deleting a resource group deletes everything in it, so locks are here too.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: down

t: "Tenant (your directory)"
s: "Subscription\n(bill and limits)"
g: "Resource group\n(things that live together)"
r: "VM, disk, network"

t -> s -> g -> r
```

## Sign in

```bash
az login                          # opens the browser
az login --use-device-code        # on a server without a browser
az login --tenant <tenant-id>     # if you have several directories
az login --identity               # on an Azure VM with a managed identity
az logout
```

`az login -u <user> -p <password>` doesn't work with a second factor. For scripts outside Azure, use a service principal with **federated credentials**, so that there's no password at all. GitHub Actions and Azure DevOps support this.

## Subscriptions

```bash
az account list --query "[].{name:name, id:id, state:state, default:isDefault}" --output table
az account set --subscription "<name-or-id>"
az account show --query "{name:name, id:id, user:user.name}" --output table
```

## Resource groups

```bash
az group list --output table
az group create --name rg-shop-prod --location westeurope --tags owner=shop environment=prod
az resource list --resource-group rg-shop-prod --output table
az group update --name rg-shop-prod --set tags.costcenter=4711
```

`--set tags.<name>` adds one tag. `--tags` replaces **all** tags.

## Locks

A lock stops accidents, also by administrators.

```bash
az lock create --name dont-delete --lock-type CanNotDelete --resource-group rg-shop-prod --notes "Production. Owner: shop team"
az lock list --resource-group rg-shop-prod --output table
```

| Type | Effect |
|---|---|
| `CanNotDelete` | You can change things, but not delete them |
| `ReadOnly` | No changes. It has side effects: for example, listing storage keys and starting VMs stop working |

`CanNotDelete` is right nearly always. It protects the resource, **not the data in it**: blobs can still be deleted.

## Delete a resource group

There's no undo. Some services keep deleted things for a while, but not VMs, networks and disks.

1. Check the subscription: `az account show`.
2. List **everything** in the group, and save the list:

    ```bash
    az resource list --resource-group <group> --query "[].{name:name, type:type}" --output table
    ```

3. Ask the owner. Look for things that others use: networks, DNS zones, key vaults, backup vaults.
4. Restore a backup of important data elsewhere, as a test.
5. Have a second person compare the name. Then use `az group delete --name <group>` **without** `--yes`, and read the question.

## Sources

- [Sign in with the Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli)
- [Locks](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources)
- [Delete resource groups](https://learn.microsoft.com/azure/azure-resource-manager/management/delete-resource-group)

## See also

- [Azure CLI Reference](../index.md)
- [Azure Governance](../../governance/index.md)
