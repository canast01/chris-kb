---
tags:
  - azure
  - ai
description: "Monitor Azure OpenAI with the right metric names: requests by status code, tokens, response time and blocked content, plus logs and an alert for 429."
---
# Azure OpenAI — Monitoring

<div class="kb-summary">
See how much is used, how fast it is, and what fails.

*Applies to: Azure OpenAI and Microsoft Foundry*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
r: "Your resource"
m: "Metrics:\nalways on"
l: "Logs: only after\nyou switch them on"
a: "Alerts and charts"
q: "Search with KQL"
r -> m -> a
r -> l -> q
```

## The important numbers

| Question | Metric |
|---|---|
| How many calls? How many failed? | `AzureOpenAIRequests`, split by **StatusCode** |
| How many tokens went in? | `ProcessedPromptTokens` |
| How many came out? | `GeneratedTokens` |
| Both together | `TokenTransaction` |
| How long until the **first** answer? | `AzureOpenAITimeToResponse` (for streaming) |
| How long until the **whole** answer? | `AzureOpenAITTLTInMS` |
| Is the service itself fine? | `AzureOpenAIAvailabilityRate` |
| How full is reserved capacity (PTU)? | `AzureOpenAIProvisionedManagedUtilizationV2` |
| How much was blocked by the filter? | `RAIRejectedRequests` |

**There's no own metric for 429 or 5xx.** They're inside `AzureOpenAIRequests`. The general metrics `Latency`, `ClientErrors`, `ServerErrors` and `BlockedCalls` are [not for Azure OpenAI](https://learn.microsoft.com/en-us/azure/foundry/openai/monitor-openai-reference), although the portal shows them.

Split by `ModelDeploymentName` to see each deployment.

## Look at them

Calls in the last hour, by status code:

```bash
az monitor metrics list \
  --resource "/subscriptions/SUB_ID/resourceGroups/my-rg/providers/Microsoft.CognitiveServices/accounts/my-aoai-resource" \
  --metric AzureOpenAIRequests \
  --dimension StatusCode \
  --aggregation Total --interval PT5M --offset 1h \
  --output table
```

All names that your resource knows:

```bash
az monitor metrics list-definitions \
  --resource "/subscriptions/SUB_ID/resourceGroups/my-rg/providers/Microsoft.CognitiveServices/accounts/my-aoai-resource" \
  --query "[].name.value" --output tsv
```

## An alert for "too many requests"

```bash
az monitor metrics alert create \
  --name aoai-429 --resource-group my-rg \
  --scopes "/subscriptions/SUB_ID/resourceGroups/my-rg/providers/Microsoft.CognitiveServices/accounts/my-aoai-resource" \
  --condition "total AzureOpenAIRequests > 50 where StatusCode includes 429" \
  --window-size 5m --evaluation-frequency 1m \
  --action MY_ACTION_GROUP_ID
```

50 is only an example. Look at a normal week first.

| Code | Means | Do |
|---|---|---|
| 401, 403 | Key, role or network | [Security](../security/index.md), [Networking](../networking/index.md) |
| 404 | Wrong deployment name or address | Check the name of **your deployment**, not of the model |
| 429 | Over the limit | Wait and try again, slower each time. Then check [the quota](../deployments/index.md) |
| 5xx | A problem at Microsoft | Try again, and look at Azure Service Health |

## Logs

They're **off** until you make a *diagnostic setting*. Storing them costs money.

```bash
az monitor diagnostic-settings create \
  --name aoai-logs \
  --resource "/subscriptions/SUB_ID/resourceGroups/my-rg/providers/Microsoft.CognitiveServices/accounts/my-aoai-resource" \
  --workspace MY_WORKSPACE_ID \
  --logs '[{"category":"Audit","enabled":true},{"category":"RequestResponse","enabled":true}]'
```

`Audit` shows who listed keys or changed something. `RequestResponse` has one line for each call.

First look at what's there. Microsoft's own example:

```kusto
AzureDiagnostics
| take 100
| project TimeGenerated, _ResourceId, Category, OperationName, DurationMs, ResultSignature, properties_s
```

Calls and time by result, for one day:

```kusto
AzureDiagnostics
| where TimeGenerated > ago(1d)
| where ResourceProvider == "MICROSOFT.COGNITIVESERVICES" and Category == "RequestResponse"
| summarize Calls = count(), AverageMs = avg(DurationMs) by OperationName, ResultSignature
| order by Calls desc
```

`properties_s` holds more details as JSON. Look at some lines before you give other people access to the logs. **Need the questions and answers themselves?** Save them in your own application, and clear that with data protection first.

Nothing here was run on a production system.

Sources: [Metrics and logs](https://learn.microsoft.com/en-us/azure/foundry/openai/monitor-openai-reference), [Response time](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/latency), [Monitor Azure OpenAI](https://learn.microsoft.com/en-us/azure/foundry-classic/openai/how-to/monitor-openai).
