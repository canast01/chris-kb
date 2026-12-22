---
tags:
  - azure
  - cli
  - security
description: "Azure CLI commands for Key Vault: list secrets and end dates, set a secret without showing it, roles, soft delete, and restoring a deleted secret."
---
# Azure CLI — Key Vault

<div class="kb-summary">
Passwords, keys and certificates for applications. Look at names and dates as often as you like, but show a value only when you really need it.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

s: "Secret"
d: "Deleted\n(90 days)"
p: "Gone forever"

s -> d: "delete"
d -> s: "recover"
d -> p: "after 90 days,\nor purge"
```

## Look

```bash
az keyvault list --output table
az keyvault show --name <vault> --query "properties.{rbac:enableRbacAuthorization, purgeProtection:enablePurgeProtection, days:softDeleteRetentionInDays, public:publicNetworkAccess}"

# Names and end dates, no values
az keyvault secret list --vault-name <vault> --query "sort_by([].{name:name, ends:attributes.expires, on:attributes.enabled}, &name)" --output table
az keyvault key list --vault-name <vault> --output table
az keyvault certificate list --vault-name <vault> --query "[].{name:name, ends:attributes.expires}" --output table
```

## Use a secret in a script

```bash
DB_PASSWORD=$(az keyvault secret show --vault-name <vault> --name db-password --query value --output tsv)
```

Don't use `echo` with it, and don't use `set -x`. Without `$(…)`, the value appears on the screen and in the log of your pipeline. Applications should read the secret themselves with a managed identity.

## Save a secret

```bash
umask 077
read -rs VALUE && printf '%s' "$VALUE" > ./secret.tmp && unset VALUE
az keyvault secret set --vault-name <vault> --name db-password \
  --file ./secret.tmp --encoding utf-8 --expires 2027-06-30T00:00:00Z --output none
rm ./secret.tmp
```

`--value` is shorter, but the secret stays in the shell history. `--output none` is important too: otherwise the command shows the value.

Saving creates a new version. The old one stays, and applications with a fixed version keep using it.

## Create a vault

```bash
az keyvault create --resource-group <rg> --name <vault> --location westeurope \
  --enable-rbac-authorization true --enable-purge-protection true --retention-days 90
```

- **Purge protection can't be turned off again**, and that's good. It isn't on by default. Without it, an attacker can delete your keys forever.
- `--retention-days` can't be changed later.
- The name has to be free in all of Azure. A deleted vault keeps its name until its time is over.

## Roles

| Role | For |
|---|---|
| Key Vault Reader | See names and settings, not values |
| Key Vault Secrets User | Read secrets: applications |
| Key Vault Secrets Officer | Create and change secrets |
| Key Vault Certificates Officer | Certificates |
| Key Vault Administrator | Everything in the vault |

The role "Owner" of the vault can't read secrets, but it can give itself the role. Older vaults use **access policies** instead of roles. New vaults use roles since API version 2026-02-01, which Azure CLI 2.90.0 and later use.

Changing an existing vault from policies to roles makes all policies ineffective **at once**. Give the roles first. See [Microsoft's steps](https://learn.microsoft.com/azure/key-vault/general/rbac-migration).

## Restore something deleted

```bash
az keyvault secret list-deleted --vault-name <vault> --output table
az keyvault secret recover --vault-name <vault> --name <secret>

az keyvault list-deleted --output table
az keyvault recover --name <vault>
```

After you restore a **vault**, its role assignments and event subscriptions are missing. Create them again.

## Common errors

| Problem | Cause | Solution |
|---|---|---|
| `ForbiddenByRbac` | Role missing, or not active yet | Check the role. Wait some minutes |
| `ForbiddenByFirewall` | Your address isn't allowed | Use the private endpoint |
| `SecretNotFound` | Deleted, or wrong vault | `list-deleted` |
| `ObjectIsDeletedButRecoverable` | The name is still used by a deleted secret | Restore it instead |
| 429 | Too many requests | The application should keep the value for a while |

## Sources

- [Roles for Key Vault](https://learn.microsoft.com/azure/key-vault/general/rbac-guide)
- [Roles as the default](https://learn.microsoft.com/azure/key-vault/general/access-control-default)
- [Soft delete](https://learn.microsoft.com/azure/key-vault/general/soft-delete-overview)

## See also

- [Key Vault](../../security/key-vault/index.md)
- [Secrets](../../security/secrets/index.md)
