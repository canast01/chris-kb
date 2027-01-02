---
tags:
  - azure
  - cli
description: "How to work with the Azure CLI: sign in, choose the right subscription, format output, find commands, and pages with commands for each service."
---
# Azure CLI Reference

<div class="kb-summary">
The Azure CLI (`az`) does nearly everything that the portal does, and you can repeat it. This page shows how to work safely with it. The commands are on the pages below.

*Applies to: Azure CLI 2.x*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="account/">
  <strong>Account</strong>
  <span>Sign in, subscriptions, resource groups, locks</span>
</a>

<a class="kb-card" href="virtual-machines/">
  <strong>Virtual Machines</strong>
  <span>List, start, stop, resize, run a command</span>
</a>

<a class="kb-card" href="disks/">
  <strong>Disks</strong>
  <span>Disks, snapshots, unused disks</span>
</a>

<a class="kb-card" href="storage/">
  <strong>Storage</strong>
  <span>Accounts, containers, blobs, temporary links</span>
</a>

<a class="kb-card" href="networking/">
  <strong>Networking</strong>
  <span>Networks, firewall rules, routes, tests</span>
</a>

<a class="kb-card" href="identity/">
  <strong>Identity & RBAC</strong>
  <span>Users, groups, apps, roles</span>
</a>

<a class="kb-card" href="key-vault/">
  <strong>Key Vault</strong>
  <span>Secrets, keys, certificates</span>
</a>

<a class="kb-card" href="monitor/">
  <strong>Monitor & Alerts</strong>
  <span>Who changed what, metrics, alerts</span>
</a>

<a class="kb-card" href="aks/">
  <strong>AKS</strong>
  <span>Clusters, node pools, upgrades</span>
</a>

<a class="kb-card" href="backup/">
  <strong>Backup & Recovery</strong>
  <span>Vaults, jobs, restore a VM</span>
</a>

</div>

## In one picture

```d2
direction: down

you: "You\n(with second factor)"
app: "Script\n(managed identity)"
az: "az"
arm: "Azure Resource Manager"
data: "Data: blobs,\nsecrets"

you -> az
app -> az
az -> arm: "create, change, list"
az -> data: "needs its own role"
```


## Before every change

```bash
az version                       # is it current?
az account show --output table   # the right subscription?
```

Most accidents happen in the wrong subscription. So write `--subscription <id>` into scripts, and don't rely on the default.

## Output

| Option | Good for |
|---|---|
| `--output table` | Reading. It hides many fields |
| `--output json` | Everything (default) |
| `--output tsv` | Scripts: only the value, without quotes |
| `--query '<JMESPath>'` | Only the fields that you need |

```bash
az vm list --query "[?location=='westeurope'].{name:name, size:hardwareProfile.vmSize}" --output table
```

`az` lists only what's in the current subscription. To search all subscriptions, use Resource Graph:

```bash
az graph query -q "Resources | where type =~ 'microsoft.compute/virtualmachines' | project name, resourceGroup, subscriptionId, location"
```

The first use installs the extension `resource-graph`.

## Find a command

```bash
az vm --help
az vm resize --help
```

## In scripts

- Use a managed identity: `az login --identity`. Since October 2025, Microsoft has been requiring a second factor from **user accounts** for changes with `az`. A script can't answer that.
- Don't write passwords into commands. They stay in the shell history and in logs.
- Stop at the first error with `set -euo pipefail`.
- Long tasks: `--no-wait`, then `az <service> wait` or look again later.
- Avoid `--yes` for deletions. The question is there for a reason.

## Common errors

| Problem | Cause | Solution |
|---|---|---|
| `AADSTS50076` | A second factor is needed | Sign in with the browser. For scripts, use a managed identity |
| `AuthorizationFailed` | Your role lacks the right, or a new role isn't active yet | [Check the role](identity/index.md#who-has-access). New roles can take some minutes |
| `ResourceNotFound` although it's there | Wrong subscription | `az account show` |
| `SubscriptionNotRegistered` or `MissingSubscriptionRegistration` | The service isn't turned on for the subscription | `az provider register --namespace <name>`, for example `Microsoft.Compute` |
| `ScopeLocked` | A lock protects it | Ask who set the lock and why |
| `is misspelled or not recognized` | Old version | `az upgrade` |

## Sources

- [Azure CLI commands](https://learn.microsoft.com/cli/azure/reference-index)
- [Second factor and automation](https://learn.microsoft.com/cli/azure/authenticate-azure-cli-mfa)
- [Output formats](https://learn.microsoft.com/cli/azure/format-output-azure-cli)

## See also

- [Azure Operations](../operations/index.md)
- [Azure Troubleshooting](../troubleshooting/index.md)
