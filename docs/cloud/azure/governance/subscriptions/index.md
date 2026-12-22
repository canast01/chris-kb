---
tags:
  - azure
description: "An Azure subscription is a logical unit of Azure services that links to an Azure account. Subscriptions are the primary billing and access control..."
---
# Subscriptions

<div class="kb-summary">
An Azure subscription is a logical unit of Azure services that links to an Azure account. Subscriptions are the primary billing and access control boundary. Understanding subscription types, limits, and management operations is essential for scalable Azure governance.

*Applies to: Azure*
</div>

## Azure Subscription Governance Model

![Azure Subscription Governance Model](../../../../assets/cloud-azure-governance-subscriptions-mermaid-svg.svg)

## Subscription Types

| Type | Description | Use Case |
|---|---|---|
| Pay-As-You-Go | Billed monthly for actual usage | Development, small workloads |
| Enterprise Agreement (EA) | Pre-committed spend with discounts | Large enterprises |
| Microsoft Customer Agreement (MCA) | Modern EA replacement | New enterprise enrolments |
| Visual Studio / Dev/Test | Discounted rates for development | Dev and test environments |
| Free Trial / Azure for Students | Limited credits | Learning and experimentation |

## Managing Subscriptions

```bash
# List all subscriptions accessible to the current account
az account list \
  --output table

# Show details of the current subscription
az account show

# Set a default subscription for CLI commands
az account set \
  --subscription <subscription-id-or-name>

# Rename a subscription
az account subscription rename \
  --id <subscription-id> \
  --name "sub-production-app1"

# Cancel a subscription (irreversible after 90 days)
az account subscription cancel \
  --id <subscription-id>
```

## Moving Resources Between Subscriptions

Resources can be moved between subscriptions as long as the target subscription is in the same tenant and the resource type supports cross-subscription moves.

```bash
# Validate a move operation before executing it
az resource invoke-action \
  --action validateMoveResources \
  --ids "/subscriptions/<source-sub-id>/resourceGroups/<source-rg>" \
  --request-body '{
    "resources": [
      "/subscriptions/<source-sub-id>/resourceGroups/<source-rg>/providers/Microsoft.Compute/virtualMachines/vm-web-01"
    ],
    "targetResourceGroup": "/subscriptions/<target-sub-id>/resourceGroups/<target-rg>"
  }'

# Move resources to a different subscription
az resource move \
  --ids "/subscriptions/<source-sub-id>/resourceGroups/<source-rg>/providers/Microsoft.Compute/virtualMachines/vm-web-01" \
  --destination-group <target-rg> \
  --destination-subscription-id <target-sub-id>
```

### Resource Types That Cannot Be Moved Cross-Subscription

| Resource Type | Move Limitation |
|---|---|
| Azure Active Directory Domain Services | Cannot be moved |
| Azure Backup vaults (with data) | Requires data migration first |
| ExpressRoute circuits | Cannot be moved |
| Azure Kubernetes Service (AKS) | Limited support; check current docs |
| Application Gateway V1 | Cannot be moved |

## Subscription Policies

Policies can be applied directly to subscriptions or inherited from management groups.

```bash
# List all policy assignments on a subscription
az policy assignment list \
  --scope "/subscriptions/<subscription-id>" \
  --output table

# Apply a subscription-level policy
az policy assignment create \
  --name "allowed-regions-sub" \
  --policy "e56962a6-4747-49cd-b67b-bf8b01975c4f" \
  --scope "/subscriptions/<subscription-id>" \
  --params '{"listOfAllowedLocations": {"value": ["uksouth", "ukwest"]}}'

# Move subscription to a management group
az account management-group subscription add \
  --name mg-production \
  --subscription <subscription-id>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The subscription is already assigned to a management group.` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

## Subscription Limits

| Resource | Default Limit | Notes |
|---|---|---|
| Resource groups per subscription | 980 | Can be increased via support request |
| Resources per resource group | 800 per type | Check per-type limits |
| VNets per subscription | 1,000 | |
| Public IP addresses | 1,000 | |
| Role assignments | 4,000 | Hard limit; cannot be increased |
| Policy assignments | 200 | Per scope |

```bash
# Check current usage against subscription limits
az network list-usages \
  --location uksouth \
  --output table

az vm list-usage \
  --location uksouth \
  --output table
```

## Subscription Tagging

Tag subscriptions themselves to enable filtering and reporting in cost management.

```bash
# Tag a subscription
az tag create \
  --resource-id "/subscriptions/<subscription-id>" \
  --tags environment=production team=platform cost-centre=CC-1001

# List tags on a subscription
az tag list \
  --resource-id "/subscriptions/<subscription-id>"
```
