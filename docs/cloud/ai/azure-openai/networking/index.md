---
tags:
  - azure
  - networking
description: "Private access to Azure OpenAI: private endpoint, the three DNS zones, testing, and closing public access in a safe order."
---
# Azure OpenAI — Networking

<div class="kb-summary">
Make it private in the right order, so that no app loses access.

*Applies to: Azure OpenAI and Microsoft Foundry*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Private endpoint"
b: "DNS names"
c: "Every app\ntested?" {shape: diamond}
d: "Close public access"
e: "Fix DNS or route"
a -> b -> c
c -> d: "yes"
c -> e: "no"
e -> c
```

**At first, everybody on the internet can reach the address.** They still need a key or a sign-in. A private endpoint alone **doesn't change that**: you must close public access yourself, at the end.

## Three ways

| Way | Good for | Think of |
|---|---|---|
| Public | Tests | No network protection |
| Only some addresses | Offices and servers with fixed addresses | **All** outgoing addresses must be in the list |
| **Private endpoint** | Production | Needs DNS, and a way from your network into Azure |

## Before you begin

- [ ] The resource has its own name in the address (*custom subdomain*)
- [ ] You know every app and person that uses it, and from which network
- [ ] You know who runs DNS, in Azure and at home
- [ ] You asked if the zones below **already exist**

## 1. Private endpoint

This adds a private address. Public access still works.

```bash
az network private-endpoint create \
  --name aoai-pe --resource-group my-rg --location eastus \
  --vnet-name my-vnet --subnet private-endpoints \
  --private-connection-resource-id "/subscriptions/SUB_ID/resourceGroups/my-rg/providers/Microsoft.CognitiveServices/accounts/my-aoai-resource" \
  --group-id account --connection-name aoai-connection
```

## 2. DNS

A Foundry resource can have **three** names. Each one that your apps use needs its zone:

| Address | Private zone |
|---|---|
| `NAME.openai.azure.com` | `privatelink.openai.azure.com` |
| `NAME.cognitiveservices.azure.com` | `privatelink.cognitiveservices.azure.com` |
| `NAME.services.ai.azure.com` | `privatelink.services.ai.azure.com` |

Changed an older Azure OpenAI resource to Foundry? Then you must [make the private endpoint again](https://learn.microsoft.com/en-us/azure/foundry/how-to/upgrade-azure-openai), or two of the names are missing.

What's there already? These only read:

```bash
az network private-dns zone list --output table
az network private-dns link vnet list --resource-group my-rg --zone-name privatelink.openai.azure.com --output table
az network private-dns record-set a list --resource-group my-rg --zone-name privatelink.openai.azure.com --output table
```

!!! danger "Linking a zone can cut off other systems"
    A linked zone answers for **every** name in it. If a name has no record there, DNS says that it doesn't exist, **even for a resource of another team** that is still public. ([Microsoft](https://learn.microsoft.com/troubleshoot/azure/private-link/troubleshoot-private-endpoint-dns-resolution)) So first list all names that this network uses, and link **one network at a time**, with approval.

Put the endpoint's record into an existing zone:

```bash
az network private-endpoint dns-zone-group create \
  --resource-group my-rg --endpoint-name aoai-pe --name default \
  --private-dns-zone privatelink.openai.azure.com --zone-name openai
```

Your own DNS servers at home must forward these names to Azure. Ask the network team.

## 3. Test

From **every** network that has an app:

```bash
nslookup my-aoai-resource.openai.azure.com
curl -s -o /dev/null -w '%{http_code}\n' https://my-aoai-resource.openai.azure.com/openai/v1/models
```

- `nslookup` must show the **private** address of the endpoint
- `curl` without a key should give **401**. That's good here: the way is open, and only the sign-in is missing
- Then test the real app. **"Approved" at the connection doesn't prove that an app uses it**

## 4. Close public access

Only when every app is tested. In the portal: **Networking > Firewalls and virtual networks**, then *Disabled*, or *Selected networks*.

With *Selected networks*, **add the addresses first**, then switch:

```bash
az cognitiveservices account network-rule add --resource-group my-rg --name my-aoai-resource --ip-address 203.0.113.0/24
az cognitiveservices account network-rule list --resource-group my-rg --name my-aoai-resource
```

Switching first [blocks everything](https://learn.microsoft.com/en-us/azure/ai-services/cognitive-services-virtual-networks) that isn't in the list. Have somebody ready who can switch it back, and test all apps again right away.

## Something doesn't work

| What you see | Often the reason |
|---|---|
| The name shows a **public** address | The zone isn't linked, or your own DNS doesn't forward |
| `NXDOMAIN` | The zone is linked, but the record is missing |
| 403 and a text about public access or a virtual network | The call came from outside. Check DNS first |
| 401 | The network is fine. Look at [the sign-in](../security/index.md) |
| Timeout | A route or a network security group blocks port 443 |

**Don't link a zone or open public access just to clear an error.** Ask the network and security teams.

Nothing here was run on a production system.

Sources: [DNS zones](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns), [Network rules](https://learn.microsoft.com/en-us/azure/ai-services/cognitive-services-virtual-networks), [From Azure OpenAI to Foundry](https://learn.microsoft.com/en-us/azure/foundry/how-to/upgrade-azure-openai).

## See also

- [Azure OpenAI](../index.md)
- [Security](../security/index.md)
