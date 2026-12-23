---
tags:
  - azure
  - security
description: "Azure Key Vault secrets: do you need one at all, store it without traces, use it from App Service, VMs, Kubernetes and pipelines, change it without an outage, and expiry."
---
# Azure — Key Vault Secrets

<div class="kb-summary">
A secret is a password, connection string or token. The best secret is the one you don't need.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

q: "Can the service use\na managed identity?"
no: "No secret needed"
kv: "Secret in Key Vault"
app: "Program reads it\nat the start"

q -> no: "yes"
q -> kv: "no"
kv -> app
```

## Before you begin

- **Key Vault Secrets Officer** to write, **Key Vault Secrets User** to read.
- Is the secret needed at all? Azure SQL, Storage, Service Bus and many others accept a [managed identity](../../identity/managed-identities/index.md).
- Never write a secret as text in a command. It stays in the history of the shell and in the process list.

## Store

From a file, which you delete afterwards:

```bash
umask 077
read -rs SECRET && printf '%s' "$SECRET" > /tmp/s && unset SECRET
az keyvault secret set --vault-name <vault> --name db-password --file /tmp/s --encoding utf-8 \
  --expires "$(date -u -d '+180 days' +%Y-%m-%dT%H:%M:%SZ)" --content-type "SQL user shop, owner: team shop" --output none
rm /tmp/s
```

- `--output none`, because otherwise the command shows the value.
- `printf` instead of `echo`: `echo` adds a line break, and then the password is wrong.
- `date -d` works on Linux. On a Mac, write the date by hand.
- The **expiry date** is only a reminder. An expired secret **can still be read**, so to stop it you must disable it. The content type says what it is and whom to ask.

A new value with the same name becomes a new **version**. Old versions stay and still work until you disable them.

## Use

| Where | How |
|---|---|
| App Service, Functions | Setting with the value `@Microsoft.KeyVault(SecretUri=https://<vault>.vault.azure.net/secrets/db-password)` |
| VM | Program uses the Azure library and the identity of the VM |
| Kubernetes | *Secrets Store CSI driver*, add-on `azure-keyvault-secrets-provider` |
| Bicep, ARM | `getSecret()`, the value doesn't appear in the deployment log |
| GitHub Actions | Sign in with OIDC, fetch it in the job, mask it |

**Always without a version** in the address. Otherwise you must change the setting after each new password. App Service fetches the new value within 24 hours, or at once after a restart.

## Change a password without an outage

If both sides change at different times, the application stands still. With two accounts it doesn't:

1. The database has two users, `shop_a` and `shop_b`. The application uses `shop_a`.
2. Give `shop_b` a new password.
3. Write the name and password of `shop_b` into the secret, as a new version.
4. Restart the application, or wait until it has the new value.
5. Check that nobody uses `shop_a` anymore.
6. Next time the other way round.

Storage accounts have two keys for exactly this reason.

Key Vault itself **doesn't** change passwords in other systems. For that, you need a function that's started by the event *near expiry*.

## What expires soon?

```bash
az keyvault secret list --vault-name <vault> --query "sort_by([?attributes.expires!=null].{name:name, until:attributes.expires}, &until)" --output table
az keyvault secret list --vault-name <vault> --query "[?attributes.expires==null].name" --output tsv
```

The second list shows secrets **without** an expiry date.

Key Vault sends the event `SecretNearExpiry` 30 days before. Connect it with **Events** → **Event Subscription** to a Logic App that opens a ticket.

## A secret became public

1. Change it **at the source** (database, app), now. Not only in the vault.
2. Disable the old version: `az keyvault secret set-attributes --vault-name <vault> --name <name> --version <old> --enabled false`
3. In the log of the database: who has used it?
4. Deleting it from Git isn't enough. It stays in the history, and robots find it within minutes.

## Common errors

| Problem | Cause | Solution |
|---|---|---|
| App Service shows the text `@Microsoft.KeyVault(...)` as the value | Identity or right is missing, or firewall | **Environment variables**: the column shows the reason |
| Sign-in fails, but the password is right | Line break at the end | Store it again with `printf` |
| Old password is still used | Program keeps it in memory | Restart |
| Expired secret still works | The date is only information | Disable the version |

## Sources

- [Secrets](https://learn.microsoft.com/azure/key-vault/secrets/about-secrets)
- [Good practice](https://learn.microsoft.com/azure/key-vault/secrets/secure-secrets)
- [App Service](https://learn.microsoft.com/azure/app-service/app-service-key-vault-references)
- [Change with two accounts](https://learn.microsoft.com/azure/key-vault/secrets/tutorial-rotation-dual)

## See also

- [Key Vault](../key-vault/index.md)
- [Managed Identities](../../identity/managed-identities/index.md)
