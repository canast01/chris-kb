---
tags:
  - cloud
  - ai
  - azure
description: "Azure OpenAI deployments: which type to choose, where data is processed, create one with the CLI, and move to a newer model."
---
# Azure OpenAI Deployments

<div class="kb-summary">
A deployment gives a model a name, a type and a limit.

*Applies to: Azure OpenAI (Microsoft Foundry), checked on 2026-12-31*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Must the text stay\nin the EU or US?" {shape: diamond}
g: "Global Standard"
z: "Data Zone Standard"
s: "Much traffic,\nall day long?" {shape: diamond}
p: "Look at Provisioned"
q -> g: "no"
q -> z: "yes"
g -> s
z -> s
s -> p: "yes"
```

## Which type?

| Type | Name in the CLI | Text is processed | You pay |
|---|---|---|---|
| Global Standard | `GlobalStandard` | Anywhere in the world | For tokens |
| Data Zone Standard | `DataZoneStandard` | In the zone: US, EU or APAC | For tokens |
| Standard | `Standard` | In the region or geography | For tokens |
| Global Batch | `GlobalBatch` | Anywhere in the world | Half of Global Standard. The aim is 24 hours |
| Provisioned | `GlobalProvisionedManaged`, `DataZoneProvisionedManaged` or `ProvisionedManaged` | As the name says | For each hour |

Saved data stays in the geography of the resource with every type. New models normally come to *Global* first.

## Create a deployment

```bash
az cognitiveservices account deployment create \
  --name <resource> --resource-group <group> \
  --deployment-name summaries-prod \
  --model-name gpt-6-luna --model-version "2026-09-22" --model-format OpenAI \
  --sku-name DataZoneStandard --sku-capacity 10
```

`--sku-capacity 10` means **10,000 tokens a minute**, and not 10.

**Choose a name for the job,** such as `summaries-prod`, and not for the model. Then you can change the model later, and no application has to change.

## Change the model

| Now | Ends | Microsoft's replacement |
|---|---|---|
| `gpt-4o` 2024-05-13 | **2027-01-14** | `gpt-5.1` |
| `gpt-4o` 2024-08-06 and 2024-11-20 | 2027-04-14 | `gpt-6-luna`, or `gpt-5.1` for *Standard* in a region |
| `gpt-4o-mini`, `gpt-4.1-mini` | 2027-04-14 | `gpt-6-luna`, or `gpt-5-mini` for *Standard* in a region |
| `gpt-4.1` | 2027-04-14 | Not named yet |

1. Create a **second** deployment with the new model.
2. Test it with your own examples. Newer models think first, so `temperature` can give an error.
3. Move one application, and watch errors, speed and cost.
4. Move the others.
5. Look at the requests to the old deployment for some days. Ask its owners, and only then remove it.

**Automatic upgrades:** *Standard* types can change the model by themselves, depending on `versionUpgradeOption`. With `NoAutoUpgrade`, the deployment **stops working** on the end date. *Provisioned* deployments never move by themselves.

## Change the capacity

In the Foundry portal: *Deployments* → choose it → *Edit*.

- More provisioned units only work when the region has space at that moment
- Units that you give back may not be available again
- A reservation doesn't change with it. You keep paying for its full size

## Problems

| Error | Reason | Do this |
|---|---|---|
| `DeploymentNotFound` | Wrong name, or created a moment ago | Compare the name, and wait some minutes |
| Not enough quota | The limit of the subscription in this region | [Ask for more](../model-access/index.md#quota) |
| 429 | More tokens than the deployment may use | Wait as long as `Retry-After` says, or raise the capacity |

Sources: [types](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types), [end dates](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule), [capacity in the CLI](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/automate-quota-deployments), [scaling](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/provisioned-throughput-billing).
