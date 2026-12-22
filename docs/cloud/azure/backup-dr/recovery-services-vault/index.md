---
tags:
  - azure
  - backup
  - disaster-recovery
description: "Azure Recovery Services vault: choose storage before the first backup, soft delete, immutability, two-person approval, access from a second region, and rights."
---
# Recovery Services Vault

<div class="kb-summary">
The vault keeps your backups. An attacker who gets into it can destroy everything, so protect it better than the servers.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "VMs"
v: "Vault" {
  b: "Backups"
}
g: "Resource Guard\n(other subscription)"
a: "Backup\nadministrator"

vm -> v.b
a -> v: "daily work"
a -> g: "dangerous steps:\nask first"
g -> v: "allows"
```

## Which vault?

There are two kinds, and Azure tells you which one is needed:

| Vault | For |
|---|---|
| Recovery Services vault | VMs, SQL Server and SAP HANA in VMs, Azure Files, Site Recovery |
| Backup vault | Disks, blobs, PostgreSQL, Kubernetes |

You need one for each region. It's better to have one for each environment too, so that rights stay separate.

## Create, and set it right at once

```bash
az backup vault create --resource-group <rg> --name <vault> --location <region>
az backup vault backup-properties set --resource-group <rg> --name <vault> --backup-storage-redundancy GeoRedundant --cross-region-restore-flag true
```

!!! warning "Before the first backup"
    The kind of storage can't be changed any more once there's a backup in the vault. Decide now.

| Storage | Copies | For |
|---|---|---|
| `GeoRedundant` | Also in the second region | Default, right for most |
| `ZoneRedundant` | In three zones of the region | If data must stay in the region |
| `LocallyRedundant` | In one data center | Tests |

*Cross Region Restore* lets **you** restore in the second region whenever you want. Without it, you must wait until Microsoft declares a disaster. After the first backup it can't be turned off again. The copy there can be up to 36 hours old.

## Protection from attackers

| Protection | What it does | Advice |
|---|---|---|
| **Soft delete** | Deleted backups stay for 14 days more, up to 180 if you want | Always on in public regions. Extend it, for example to 30 days |
| **Immutable vault** | Nobody can delete or shorten backups before their time | Turn it on. First without a lock |
| **Lock for immutability** | Nobody can **ever** turn that off again | Only after you've checked how long you keep data, and what that costs |
| **Resource Guard** | Dangerous steps need the permission of a second person | The guard must belong to another person, better in another subscription |
| **No public access** | Access only through private endpoints | For high protection |

In the portal: the vault → **Properties** → **Security settings**. The *security level* there shows what's still missing.

```bash
az backup vault show --resource-group <rg> --name <vault> --query "properties.securitySettings"
```

## Who may do what?

| Role | May |
|---|---|
| Backup Reader | Look |
| Backup Operator | Back up and restore, but not delete or change policies |
| Backup Contributor | Everything except giving rights |

People who manage servers shouldn't be Backup Contributor. Otherwise one stolen account is enough for servers and backups.

## A backup was deleted

1. The vault → **Backup items** → the server shows "Soft deleted".
2. Choose **Undelete**. Then **Resume backup**.
3. Who did it? Activity log of the vault. If it wasn't one of you, treat it as an attack.

## The vault can't be deleted

That's intended. It's possible only when there's nothing in it any more: no backups, no deleted ones that are still kept, no servers in Site Recovery, no private endpoints. Ask first whether laws or contracts say how long data must stay.

## Logs

Send the category **Azure Backup Reporting Data** to a workspace with the option *Resource specific*. Then **Backup reports** show costs, failed jobs and servers for months.

## Sources

- [Create a vault](https://learn.microsoft.com/azure/backup/backup-create-recovery-services-vault)
- [Soft delete](https://learn.microsoft.com/azure/backup/backup-azure-enhanced-soft-delete-about)
- [Immutable vault](https://learn.microsoft.com/azure/backup/backup-azure-immutable-vault-concept)
- [Two-person approval](https://learn.microsoft.com/azure/backup/multi-user-authorization-concept)
- [Roles](https://learn.microsoft.com/azure/backup/backup-rbac-rs-vault)

## See also

- [Azure Backup](../azure-backup/index.md)
- [Backup Policies](../backup-policies/index.md)
