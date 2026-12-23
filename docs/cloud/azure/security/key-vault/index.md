---
tags:
  - azure
  - security
description: "Azure Key Vault: how to divide vaults, create one safely, who gets which role, network, deleted vaults, logs, and common errors such as 403 and 429."
---
# Azure — Key Vault

<div class="kb-summary">
A Key Vault keeps passwords, keys and certificates. Programs fetch them when they start, so nothing secret is in the code.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

app: "Program with\nmanaged identity"
kv: "Key Vault"
s: "Secrets"
k: "Keys"
c: "Certificates"
l: "Log: who read what"

app -> kv
kv -> s
kv -> k
kv -> c
kv -> l
```

## Before you begin

- To create a vault: **Key Vault Contributor**. That role **doesn't** allow reading secrets, and that's intended.
- To read or write content you need a second role, see below.
- Azure CLI from version 2.90.0 on creates vaults with roles (RBAC) as standard.

## How many vaults?

**One vault for each application and environment**, for example `kv-shop-prod`. Reasons:

- Whoever may read a vault can usually read everything in it.
- A test system must never reach secrets of production.
- Limits on requests apply for each vault.

A vault costs nothing; you pay for requests, and for keys in hardware.

## Create

```bash
az keyvault create --resource-group <rg> --name kv-<app>-prod --location <region> \
  --enable-rbac-authorization true --enable-purge-protection true --retention-days 90
```

- Deleted content can be brought back for 7 to 90 days. You choose the number at creation and **can't change it later**.
- **Purge protection** prevents anybody from deleting it finally before that time, attackers too. It can't be turned off again. For production always on; for disks and storage with your own key it's required.
- During this time the name is taken.

## Who may do what?

| Role | May | For |
|---|---|---|
| Key Vault Secrets User | Read secrets | Programs |
| Key Vault Secrets Officer | Also create and delete them | Pipeline, team |
| Key Vault Certificates Officer | Manage certificates | Team |
| Key Vault Crypto Service Encryption User | Use a key for storage and disks | Services |
| Key Vault Reader | See names, **not** values | Audit |
| Key Vault Administrator | Everything in the vault | Few people, through PIM |

```bash
az role assignment create --assignee-object-id <identity-object-id> --assignee-principal-type ServicePrincipal \
  --role "Key Vault Secrets User" --scope <vault-id>
```

It can take up to 10 minutes until a new right works.

**Old vaults with access policies:** find them, and change them. Whoever is *Contributor* there can give themselves access to all secrets.

```bash
for v in $(az keyvault list --query "[].name" --output tsv); do
  echo "$v $(az keyvault show --name "$v" --query properties.enableRbacAuthorization --output tsv)"
done
```

First give all programs the right roles, and only then change the vault. With the change, all policies stop at once.

## Network

A vault can be reached from the whole internet, but only with a valid sign-in. Better:

1. Create a [private endpoint](../private-link/index.md).
2. Test from the application.
3. Then turn off public access in the portal: **Networking** → **Disable public access**. Leave the exception for *trusted Microsoft services* on if disks, backup or Application Gateway use the vault. Azure DevOps isn't one of them.

## Logs

Without a [diagnostic setting](../../monitoring/diagnostic-settings/index.md), nobody knows who read a secret. Who was refused?

```kusto
AZKVAuditLogs
| where TimeGenerated > ago(1d) and HttpStatusCode in (401, 403)
| summarize count() by OperationName, CallerIpAddress, HttpStatusCode
```

A single 401 before a success is normal: that's how the program asks where to sign in.

## Common errors

| Message | Cause | Solution |
|---|---|---|
| `403 Forbidden`, caller isn't authorized | Role is missing, or too new | Check role, wait 10 minutes |
| `403`, `ForbiddenByFirewall` | Address isn't allowed | Private endpoint, or enter the address |
| `403`, public network access is disabled | You come from outside | Work from inside the network |
| `429 Too Many Requests` | Program fetches the secret at each request | Keep it in memory for some minutes, or more vaults |
| `VaultAlreadyExists` | Name is taken worldwide, or the vault is only soft deleted | `az keyvault list-deleted` |
| Name isn't found | DNS of the private endpoint is missing | [Private Link](../private-link/index.md) |

## Bring back a deleted vault

```bash
az keyvault list-deleted --resource-type vault --output table
az keyvault recover --name <vault>
```

**All role assignments and Event Grid subscriptions of the vault are gone** and must be created again. So keep them in a script or in Bicep.

## Vault or Managed HSM?

**Managed HSM** is hardware only for you, with much higher costs. You need it only if a rule demands it, for example keys that nobody else, not even in a shared system, may touch.

## Sources

- [Good practice](https://learn.microsoft.com/azure/key-vault/general/secure-key-vault)
- [Roles](https://learn.microsoft.com/azure/key-vault/general/rbac-guide)
- [New standard for access](https://learn.microsoft.com/azure/key-vault/general/access-control-default)
- [Error codes](https://learn.microsoft.com/azure/key-vault/general/rest-error-codes)

## See also

- [Secrets](../secrets/index.md)
- [Keys](../keys/index.md)
- [Certificates](../certificates/index.md)
