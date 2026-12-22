---
tags:
  - azure
  - identity
description: "Managed identities: system-assigned or user-assigned, give access, use them in code and in AKS, test the token, and solve common problems."
---
# Azure — Managed Identities

<div class="kb-summary">
An application in Azure can sign in without any password. Azure creates the identity, and renews its keys. Use this whenever the application runs in Azure.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "VM or app"
i: "Token service\n169.254.169.254"
e: "Entra ID"
kv: "Key Vault, storage,\ndatabase"

vm -> i: "1. ask for a token"
i -> e: "2. sign in"
vm -> kv: "3. use the token"
```

## Which kind?

| | System-assigned | User-assigned |
|---|---|---|
| Belongs to | One resource | Itself, and many resources can use it |
| Deleted | Together with the resource | Only if you delete it |
| Good for | One server with its own rights | Several servers with the same task, and rights before the server exists |

If in doubt, take **user-assigned**. If you create a server again, the rights are still there. But don't share one identity between applications that don't belong together.

## Set it up

```bash
az identity create --resource-group <rg> --name id-shop-app
IDENTITY=$(az identity show --resource-group <rg> --name id-shop-app --query id --output tsv)
PRINCIPAL=$(az identity show --resource-group <rg> --name id-shop-app --query principalId --output tsv)

az vm identity assign --resource-group <rg> --name <vm> --identities "$IDENTITY"

az role assignment create --assignee-object-id "$PRINCIPAL" --assignee-principal-type ServicePrincipal \
  --role "Key Vault Secrets User" --scope <key-vault-resource-id>
```

`--assignee-principal-type` avoids an error if the identity is only some seconds old.

An identity has two IDs. Roles need the **principal ID**. Code needs the **client ID**.

## In code

```python
from azure.identity import ManagedIdentityCredential
from azure.keyvault.secrets import SecretClient

credential = ManagedIdentityCredential(client_id="<client-id>")
client = SecretClient("https://<vault>.vault.azure.net", credential)
password = client.get_secret("db-password").value   # never print it
```

`DefaultAzureCredential` is practical on your PC, because it also uses `az login`. In production, use `ManagedIdentityCredential`. It's faster, and you know exactly which identity it takes.

## In AKS

Use **Workload ID**: a Kubernetes service account gets the rights of a user-assigned identity.

```bash
az aks update --resource-group <rg> --name <cluster> --enable-oidc-issuer --enable-workload-identity
ISSUER=$(az aks show --resource-group <rg> --name <cluster> --query oidcIssuerProfile.issuerUrl --output tsv)

az identity federated-credential create --resource-group <rg> --identity-name id-shop-app --name aks-shop \
  --issuer "$ISSUER" --subject system:serviceaccount:<namespace>:<service-account> \
  --audiences api://AzureADTokenExchange
```

The service account needs the annotation `azure.workload.identity/client-id`, and the pod the label `azure.workload.identity/use: "true"`.

## Test on the VM

This shows if the VM gets a token, without showing the token:

```bash
curl -s -H Metadata:true --noproxy '*' \
  'http://169.254.169.254/metadata/identity/oauth2/token?api-version=2018-02-01&resource=https://vault.azure.net' \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print('OK, client', d['client_id']) if 'access_token' in d else print(d)"
```

With several identities, add `&client_id=<client-id>`. **A token is like a password** until it expires. Don't put it into tickets.

## Remember

Everybody who can run code on the VM can use its identity. So give it only what this server needs, and never Contributor on the subscription.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| `403` | Role missing, or for the wrong ID | Compare with the principal ID |
| Role was just given, still `403` | Azure keeps tokens. Changes to **groups** of an identity can take up to 24 hours | For identities, give the role directly, not through a group |
| `Identity not found` | Not assigned to this VM | `az vm identity show` |
| `Multiple user assigned identities exist` | Azure doesn't know which one | Give the client ID |
| No answer from 169.254.169.254 | A proxy or firewall in the VM | Exclude the address from the proxy |
| VM was moved to another tenant | Identities don't move with it | Assign again |

## Sources

- [Managed identities](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview)
- [Best practices](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations)
- [Workload ID in AKS](https://learn.microsoft.com/azure/aks/workload-identity-overview)

## See also

- [App Registrations](../app-registrations/index.md)
- [Key Vault](../../security/key-vault/index.md)
