---
tags:
  - cloud
  - ai
  - azure
description: "Azure OpenAI overview: end dates for gpt-4o, a first request with the v1 API and Entra ID, deployment types and where data goes."
---
# Azure OpenAI

<div class="kb-summary">
OpenAI models that run in Microsoft Azure, with Azure sign-in, networks and bills.

*Applies to: Azure OpenAI (Microsoft Foundry), checked on 2026-12-31*
</div>

!!! danger "gpt-4o and gpt-4.1 end in 2027"
    `gpt-4o` version **2024-05-13 ends on 14 January 2027**. `gpt-4o` 2024-08-06 and 2024-11-20, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` end on **14 April 2027**. [Microsoft's list](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule).

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="deployments/">
  <strong>Deployments</strong>
  <span>Types, capacity, and how to change the model.</span>
</a>

<a class="kb-card" href="model-access/">
  <strong>Model Access</strong>
  <span>Regions, quota and end dates.</span>
</a>

<a class="kb-card" href="networking/">
  <strong>Networking</strong>
  <span>Private endpoints and DNS.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Sign-in, roles and content filters.</span>
</a>

<a class="kb-card" href="monitoring/">
  <strong>Monitoring</strong>
  <span>Tokens, errors and speed.</span>
</a>

</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Your application"
e: "Entra ID"
r: "Azure OpenAI resource"
d: "Deployment\n(a name that you choose)"
m: "Model and version"
a -> e: "1. get a token"
a -> r: "2. send the request"
r -> d -> m
```

**You call the name of the deployment, and not the name of the model.**

## First request

Without a key, using Entra ID. Your account or managed identity needs the role *Cognitive Services OpenAI User*:

```python
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

token = get_bearer_token_provider(
    DefaultAzureCredential(), "https://ai.azure.com/.default")

client = OpenAI(
    base_url="https://<resource>.openai.azure.com/openai/v1/",
    api_key=token,
)
r = client.responses.create(
    model="<deployment>",
    input="What is a VLAN?",
    store=False,
)
print(r.output_text)
```

With the **v1 API**, you use the normal `OpenAI` client, and you don't need a dated `api-version` any more.

## Which version do you use now?

```bash
az cognitiveservices account deployment list \
  --name <resource> --resource-group <group> \
  --query "[].{name:name, model:properties.model.name, version:properties.model.version, type:sku.name, upgrade:properties.versionUpgradeOption}" \
  --output table
```

Compare the result with the end dates. [How to change the model](deployments/index.md#change-the-model).

## Good to know

- **Where is the text processed?** With a *Global* type, it can be anywhere in the world. See [the types](deployments/index.md#which-type)
- **Cost:** *Standard* bills tokens. *Provisioned* bills every hour, even when nobody uses it
- **Abuse:** Microsoft checks for abuse, and text that was flagged can be reviewed
- A network without public access needs a private endpoint **and** the right DNS

Sources: [v1 API](https://learn.microsoft.com/en-us/azure/foundry/openai/api-version-lifecycle), [end dates](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule), [abuse monitoring](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/abuse-monitoring).
