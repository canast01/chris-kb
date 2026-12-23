---
tags:
  - azure
  - operations
description: "Azure CLI for operations: sign in, choose a subscription, filter and format output, find who changed what, and use it safely in scripts."
---
# Azure Operations CLI Reference

<div class="kb-summary">
The Azure CLI commands for daily operations on one page. More for each service is in the big CLI reference.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

l: "az login"
s: "az account set"
q: "Read:\nlist, show"
c: "Change:\ncreate, update"

l -> s -> q -> c
```

## Before you begin

Azure CLI 2.x, or the **Cloud Shell** in the portal, where you're already signed in.

## Sign in

```bash
az login                                   # with a browser
az login --use-device-code                 # on a server without a browser
az login --identity                        # on a VM with a managed identity
az account list --output table
az account set --subscription "<name-or-id>"
az account show --query "{name:name, id:id, tenant:tenantId}" --output table
```

**Look at the subscription before each change.** In scripts, write `--subscription` in each command instead of relying on `set`.

## Filter

```bash
az vm list --query "[].{vm:name, size:hardwareProfile.vmSize}" --output table
az vm list --query "[?location=='westeurope'].name" --output tsv
az vm list --query "[?tags.environment=='prod'].name" --output tsv
az vm list --query "length(@)"
az resource list --tag environment=prod --output table
```

| Output | For |
|---|---|
| `table` | Reading. Shows only simple fields |
| `tsv` | Variables in scripts, without quotation marks |
| `json` | Everything (standard) |
| `none` | When the answer contains secrets |

## Across all subscriptions

```bash
az graph query --output table --query "data[]" -q "resources | summarize count() by type | order by count_ desc | limit 20"
```

Much faster than a loop with `az … list`. The data is usually a few minutes old at most.

## Who was it?

```bash
az monitor activity-log list --resource-group <rg> --offset 2h \
  --query "[?status.value=='Succeeded'].{time:eventTimestamp, who:caller, what:operationName.localizedValue}" --output table
```

More: [Activity Log](../../monitoring/activity-log/index.md).

## Safe in scripts

- `set -euo pipefail` at the top, so that the script stops at an error.
- No passwords in commands. They end up in the history and in logs. Use a [managed identity](../../identity/managed-identities/index.md).
- `--what-if` for Bicep: `az deployment group what-if --resource-group <rg> --template-file main.bicep`.
- `--no-wait` starts and returns at once. Then check with `az … wait` whether it worked.
- With many calls you get **429**. The CLI waits and tries again, so don't start the same script twice in parallel.

## Find help

```bash
az vm create --help
az find "az vm resize"
az <command> --debug     # shows the real request. May contain tokens, so don't share it
```

## Verify

`az account show` shows the right subscription, and `az group list --output table` shows groups you know.

## Sources

- [Azure CLI](https://learn.microsoft.com/cli/azure/)
- [Queries](https://learn.microsoft.com/cli/azure/use-azure-cli-successfully-query)
- [All commands](https://learn.microsoft.com/cli/azure/reference-index)

## See also

- [Azure CLI Reference](../../cli-reference/index.md)
- [Azure — Scripts](../scripts/index.md)
