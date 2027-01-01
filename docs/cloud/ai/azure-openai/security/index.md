---
tags:
  - azure
  - security
description: "Secure Azure OpenAI: roles, sign-in without keys, switching keys off, your own encryption key, and the default content filters."
---
# Azure OpenAI — Security

<div class="kb-summary">
Who may use it, how apps sign in, and what the filters block.

*Applies to: Azure OpenAI and Microsoft Foundry*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Your app"
b: "Managed identity"
c: "Role: OpenAI User"
d: "Azure OpenAI,\nkeys switched off"
a -> b -> c -> d
```

## Before you begin

- You need **Owner** or **User Access Administrator** to give roles
- Ask which apps still use a key, before you switch keys off
- Try each step in a test resource first

## Roles

| Role | Call the model without a key | Make deployments | See the keys |
|---|---|---|---|
| **Cognitive Services OpenAI User** | Yes | No | No |
| **Cognitive Services OpenAI Contributor** | Yes | Yes | No |
| **Cognitive Services Contributor** | **No** | Yes | **Yes** |

Two surprises:

- *Cognitive Services Contributor* sounds strongest, but **can't call the model with Microsoft Entra ID**. It can read the keys, though, and a key opens everything
- To see the quota, people need **Cognitive Services Usages Reader** on the subscription

For apps, *OpenAI User* on this one resource is enough:

```bash
az role assignment create \
  --assignee APP_CLIENT_ID \
  --role "Cognitive Services OpenAI User" \
  --scope "/subscriptions/SUB_ID/resourceGroups/my-rg/providers/Microsoft.CognitiveServices/accounts/my-aoai-resource"
```

For Foundry projects there are own roles, for example [Foundry User](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry). It was called *Azure AI User* before.

## Sign in without a key

```python
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

token = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
client = OpenAI(
    base_url="https://my-aoai-resource.openai.azure.com/openai/v1/",
    api_key=token,
)
answer = client.responses.create(model="my-deployment", input="Hello", store=False)
print(answer.output_text)
```

In Azure it uses the app's managed identity. On your own computer it uses your `az login`. The resource needs its own name in the address (*custom subdomain*).

## Switch the keys off

**Every app that still uses a key stops working.** Move them first.

```powershell
Set-AzCognitiveServicesAccount -ResourceGroupName my-rg -Name my-aoai-resource -DisableLocalAuth $true
(Get-AzCognitiveServicesAccount -ResourceGroupName my-rg -Name my-aoai-resource).DisableLocalAuth
```

**It isn't immediate.** Old keys can work for some minutes, or [up to several hours](https://learn.microsoft.com/en-us/azure/ai-services/disable-local-auth). Try an old key: only an error **401** proves that it's done. To go back, use `$false`.

For many resources, there's a ready Azure Policy: *Azure AI Services resources should have key access disabled*.

If a key was seen by others, make a new one **at once**. Don't wait for this change.

## Your own encryption key

Data is always encrypted, with Microsoft's keys. Use your own only if a rule demands it. Then you need:

- [ ] A Key Vault in the **same region** and the same Entra tenant
- [ ] *Soft delete* **and** *purge protection* switched on
- [ ] An RSA key with **2048** bits
- [ ] A managed identity on the resource, with the role **Key Vault Crypto Service Encryption User**
- [ ] *Trusted Microsoft services* allowed, if the Key Vault has a firewall

Then choose the key in the portal, under **Encryption**. You [can go back](https://learn.microsoft.com/en-us/azure/foundry-classic/openai/encrypt-data-at-rest) to Microsoft's keys there.

!!! danger "Don't remove the key or the identity"
    Without them, Azure can't read the data any more. Training files and new fine-tuning stop working.

## Content filters

They're on by default, for questions **and** answers:

| Filter | Default |
|---|---|
| Hate, violence, sexual, self-harm | Blocks **medium and high** |
| Attacks in the user's text (*jailbreak*) | On |
| Attacks hidden in **documents** | **Off.** Switch it on if your app reads files or web pages |
| Protected text and code, in answers | On |

- You can make them stricter or looser yourself. **Switching them off needs Microsoft's approval**
- A blocked **question** gives an error. A blocked **answer** can come back cut off. Your app must handle both
- They make mistakes, in both directions. Test with your own examples

## Checklist

- [ ] Apps use managed identities, and keys are off
- [ ] Each app has only *OpenAI User*, and only on its resource
- [ ] The network is [private or limited](../networking/index.md)
- [ ] [Logs](../monitoring/index.md) are on, and somebody looks at them
- [ ] The document filter is on, if you use documents

Nothing here was run on a production system.

Sources: [Roles](https://learn.microsoft.com/en-us/azure/foundry-classic/openai/how-to/role-based-access-control), [Keys off](https://learn.microsoft.com/en-us/azure/ai-services/disable-local-auth), [Encryption](https://learn.microsoft.com/en-us/azure/foundry-classic/openai/encrypt-data-at-rest), [Default filters](https://learn.microsoft.com/en-us/azure/foundry/guardrails/default-safety-policies).

## See also

- [Azure OpenAI](../index.md)
- [Networking](../networking/index.md)
