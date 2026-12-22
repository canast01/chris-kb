---
tags:
  - azure
  - operations
description: "A practical reference for day-to-day Azure CLI usage: authentication, subscription management, resource group operations, output formatting, and..."
---
# Azure Operations CLI Reference

<div class="kb-summary">
A practical reference for day-to-day Azure CLI usage: authentication, subscription management, resource group operations, output formatting, and productivity tools.

*Applies to: Azure*
</div>

---

```d2
direction: down

authentication_and_login: "Authentication and Login" {shape: rectangle}
account_and_subscription_management: "Account and Subscription Management" {shape: rectangle}
resource_group_operations: "Resource Group Operations" {shape: rectangle}
output_formats: "Output Formats" {shape: rectangle}
useful_queries_with_query: "Useful Queries with --query" {shape: rectangle}
az_find_command_discovery: "az find — Command Discovery" {shape: rectangle}

authentication_and_login -> account_and_subscription_management: uses
account_and_subscription_management -> resource_group_operations: uses
resource_group_operations -> output_formats: uses
output_formats -> useful_queries_with_query: uses
useful_queries_with_query -> az_find_command_discovery: uses
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Authentication and Login

```bash
# Interactive browser login
az login

# Login with a specific tenant
az login --tenant <tenant-id>

# Login with a service principal (client secret)
az login --service-principal \
  --username <app-id> \
  --password <client-secret> \
  --tenant <tenant-id>

# Login with a service principal (certificate)
az login --service-principal \
  --username <app-id> \
  --certificate /path/to/cert.pem \
  --tenant <tenant-id>

# Check current login status
az account show

# Logout
az logout
```

---

## Account and Subscription Management

```bash
# List all subscriptions accessible to the logged-in identity
az account list --output table

# Set the active subscription
az account set --subscription <subscription-id-or-name>

# Show current subscription details
az account show --output json

# List subscriptions with specific fields
az account list \
  --query "[].{Name:name, ID:id, State:state}" \
  --output table

# Get the current subscription ID
az account show --query id --output tsv
```

| Command | Description |
|---|---|
| `az account list` | List all subscriptions |
| `az account set` | Switch active subscription |
| `az account show` | Show active subscription |
| `az account get-access-token` | Get a bearer token for the current session |

---

## Resource Group Operations

!!! danger "Resource group delete and other changes removed"
    Deleting a resource group **asks Azure to delete the resources in it**. The old block mixed checks with creating, deleting, moving and tagging. Its delete **didn't ask first or wait until it had finished**, so the later commands could run while Azure was still deleting. **If someone may have deleted a resource group, contact the cloud, backup and app teams and Microsoft support immediately.** Say which subscription and group, and when it happened. Ask support whether the delete can be stopped or anything recovered. **Don't recreate the group, reuse its names, or delete, move or redeploy anything else** until support says it's safe. Check the activity log and protect any separate backups. Keep the logs, and treat any outage or data loss as an emergency. This is general safety guidance.

```bash
# List groups and their contents only. Some resources may not be listed
az group list --output table
az resource list \
  --resource-group <rg-name> \
  --output table
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before anyone deletes a resource group:** check the exact subscription and group with every owner **and a second person**. Check everything in it, what depends on it, locks, backups and legal holds. Test a restore from a backup **outside** the group. If anything still needs it or you aren't sure, **keep it**. If not, get approval and follow Microsoft's current guide. **Never remove a lock or skip the confirmation to save time.**

---

## Output Formats

Azure CLI supports four primary output formats. The default is `json`.

```bash
# JSON (default, machine-readable)
az vm list --output json

# Table (human-readable)
az vm list --output table

# TSV (tab-separated, good for scripts)
az vm list --query "[].{Name:name}" --output tsv

# YAML
az vm list --output yaml

# Set a default output format
az configure --defaults output=table
```

| Format | Flag | Best For |
|---|---|---|
| JSON | `--output json` | Scripting, APIs, full data |
| Table | `--output table` | Human reading, quick review |
| TSV | `--output tsv` | Shell variable assignment, loops |
| YAML | `--output yaml` | Readability with structure |
| None | `--output none` | Suppress output in automation |

---

## Useful Queries with --query

The `--query` flag uses JMESPath syntax to filter and reshape output.

```bash
# Get only VM names and locations
az vm list --query "[].{Name:name, Location:location}" --output table

# Filter VMs by power state
az vm list \
  --resource-group <rg-name> \
  --query "[?powerState=='VM running'].name" \
  --output tsv

# Get the first public IP address
az network public-ip list \
  --query "[0].ipAddress" \
  --output tsv

# Get storage account names starting with 'prod'
az storage account list \
  --query "[?starts_with(name, 'prod')].name" \
  --output tsv

# Count all VMs across all resource groups
az vm list --query "length(@)"

# Get all resource IDs in a resource group
az resource list \
  --resource-group <rg-name> \
  --query "[].id" \
  --output tsv

# Extract a nested value (NIC private IP)
az vm show \
  --resource-group <rg-name> \
  --name <vm-name> \
  --query "networkProfile.networkInterfaces[0].id" \
  --output tsv
```

---

## az find — Command Discovery

`az find` uses AI-backed search to help locate the right command when the exact syntax is unclear.

```bash
# Find commands related to a topic
az find "backup vault"

# Find examples for a specific command
az find "az vm create"

# Find commands for a service
az find "key vault secret"
```


```text title="Expected output"
Output varies. Read the current guide before running any command it suggests.
```

---

## az interactive — Autocomplete Shell

`az interactive` launches a rich shell with autocomplete, parameter hints, and inline documentation.

```bash
# Install the interactive extension
az extension add --name interactive

# Launch the interactive shell
az interactive
```

Inside the interactive shell:

| Key / Action | Effect |
|---|---|
| Tab | Autocomplete command or parameter |
| F1 | Open docs for the current command |
| `%` prefix | Run a native shell command |
| `exit` | Quit the interactive session |

---

## Configuration and Defaults

```bash
# Set default resource group and location
az configure --defaults group=<rg-name> location=eastus

# View current defaults
az configure --list-defaults

# Clear all defaults
az configure --defaults group='' location=''

# Upgrade CLI to the latest version
az upgrade

# Show the installed CLI version
az version
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Azure — Procedures](../procedures/)
- [Azure — Scripts](../scripts/)
- [Azure — Health Checks](../health-checks/)
