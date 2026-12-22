---
tags:
  - azure
description: "Tags are the primary mechanism for attributing Azure costs to teams, projects, environments, and cost centres."
---
# Cost Allocation Tags

<div class="kb-summary">
Tags are the primary mechanism for attributing Azure costs to teams, projects, environments, and cost centres.

*Applies to: Azure*
</div>

```d2
direction: down

enforcement_with_policy: "Enforcement with Policy" {shape: rectangle}
cost_allocation_rules: "Cost Allocation Rules" {shape: rectangle}
tag_inheritance: "Tag Inheritance" {shape: rectangle}
reporting_on_tag_coverage: "Reporting on Tag Coverage" {shape: rectangle}

enforcement_with_policy -> cost_allocation_rules: uses
cost_allocation_rules -> tag_inheritance: uses
tag_inheritance -> reporting_on_tag_coverage: uses
```

## Enforcement with Policy

Use Azure Policy to enforce tag presence and valid values. The built-in `Require a tag on resources` and `Require a tag and its value on resources` policies cover most cases.

```bash
# Assign built-in "Require a tag on resources" policy at subscription scope
az policy assignment create \
  --name "require-cost-centre-tag" \
  --policy "871b6d14-10aa-478d-b590-94f262ecfa99" \
  --scope "/subscriptions/<subscription-id>" \
  --params '{"tagName": {"value": "cost-centre"}}'

# List all policy assignments on a subscription
az policy assignment list \
  --scope "/subscriptions/<subscription-id>" \
  --output table

# Check compliance state for the assignment
az policy state list \
  --policy-assignment "require-cost-centre-tag" \
  --query "[?complianceState=='NonCompliant'].{Resource:resourceId}" \
  --output table
```

### Policy Effect Options for Tag Enforcement

| Effect | Behaviour |
|---|---|
| `Audit` | Logs non-compliant resources; does not block creation |
| `Deny` | Blocks resource creation/update if tag is missing |
| `Modify` | Automatically adds or updates the tag at creation time |

Start with `Audit` to baseline compliance, then switch to `Deny` or `Modify` after a remediation sprint.

## Cost Allocation Rules

In Microsoft Cost Management, cost allocation rules let you redistribute shared costs (e.g., a shared networking subscription) to other subscriptions or resource groups based on tag-defined proportions.

```bash
# Cost allocation rules are managed via the Cost Management REST API or portal.
# Use the CLI to verify tag coverage before configuring allocation:

# Count resources per team tag value
az resource list \
  --query "sort_by([].{Team:tags.team, Name:name}, &Team)" \
  --output table
```

## Tag Inheritance

Tags do not automatically inherit from resource group to child resources. Use the `Inherit a tag from the resource group` built-in policy to propagate resource group tags.

```bash
# Assign tag inheritance policy for 'environment' tag
az policy assignment create \
  --name "inherit-environment-tag" \
  --policy "96670d01-0a4d-4649-9c89-2d3abc0a5025" \
  --scope "/subscriptions/<subscription-id>" \
  --params '{"tagName": {"value": "environment"}}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The policy assignment 'inherit-environment-tag' already exists at scope '/subscriptions/...'.` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

## Reporting on Tag Coverage

```bash
# Export all resources with their tags to JSON for audit
az resource list \
  --query "[].{Name:name, RG:resourceGroup, Tags:tags}" \
  --output json > resource-tags-$(date +%Y%m%d).json

# Resources with no tags at all
az resource list \
  --query "[?tags == null || tags == {}].{Name:name, RG:resourceGroup, Type:type}" \
  --output table
```
