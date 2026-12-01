---
tags:
  - azure
description: "Azure Policy evaluates resources against defined rules and enforces organisational standards across your Azure environment. Policies can audit, deny, or..."
---
# Azure Policy

<div class="kb-summary">
Azure Policy evaluates resources against defined rules and enforces organisational standards across your Azure environment. Policies can audit, deny, or automatically remediate non-compliant resources.

*Applies to: Azure*
</div>

## Built-in Policies

Azure provides hundreds of built-in policy definitions covering security, compliance, cost, and operational standards. Use them before authoring custom policies.

```bash
# List all built-in policy definitions
az policy definition list \
  --query "[?policyType=='BuiltIn'].{Name:displayName, ID:name}" \
  --output table

# Search for built-in policies by keyword
az policy definition list \
  --query "[?policyType=='BuiltIn' && contains(displayName, 'tag')]" \
  --output table

# Show details of a specific built-in policy
az policy definition show \
  --name "96670d01-0a4d-4649-9c89-2d3abc0a5025"

# Show the policy rule for a definition
az policy definition show \
  --name "96670d01-0a4d-4649-9c89-2d3abc0a5025" \
  --query "policyRule"
```


```text title="Expected output"
Name                                                          ID
────────────────────────────────────────────────────────────  ──────────────────────────────────────
Allowed locations                                             AllowedLocations
Allowed virtual machine SKUs                                  AllowedVMSkus
Append a tag and its value to resources                       AppendTagToResources
Audit VMs that do not use managed disks                       AuditVMsNotUsingManagedDisks
Require a tag and its value on resources                      RequireTagAndValue
...

Name                                                          ID
────────────────────────────────────────────────────────────  ──────────────────────────────────────
Append a tag and its value to resources                       AppendTagToResources
Require a tag and its value on resources                      RequireTagAndValue
Inherit a tag from the resource group                         InheritTagFromResourceGroup

{
  "id": "/subscriptions/12345678-1234-1234-1234-123456789012/providers/Microsoft.Authorization/policyDefinitions/96670d01-0a4d-4649-9c89-2d3abc0a5025",
  "name": "96670d01-0a4d-4649-9c89-2d3abc0a5025",
  "displayName": "Audit VMs that do not use managed disks",
  "description": "This policy audits VMs that do not use managed disks",
  "policyType": "BuiltIn",
  "mode": "All"
}

{
  "if": {
    "allOf": [
      {
        "field": "type",
        "equals": "Microsoft.Compute/virtualMachines"
      },
      {
        "field": "Microsoft.Compute/virtualMachines/storageProfile.osDisk.managedDisk",
        "exists": false
      }
    ]
  },
  "then": {
    "effect": "audit"
  }
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Policy definition not found. The policy definition with name '96670d01-0a4d-4649-9c89-2d3abc0a5025' does not exist.` | Verify the policy definition ID is correct and exists in your subscription using `az policy definition list`. |
    | `The client 'user@example.com' with object id 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx' does not have authorization to perform action 'Microsoft.Authorization/policyDefinitions/read'.` | Ensure your user account has the Policy Insights Reader or higher role assigned at the subscription level. |
### Commonly Used Built-in Policies

| Display Name | Definition ID | Effect |
|---|---|---|
| Require a tag on resources | 96670d01-0a4d-4649-9c89-2d3abc0a5025 | Deny/Modify |
| Allowed locations | e56962a6-4747-49cd-b67b-bf8b01975c4f | Deny |
| Allowed virtual machine SKUs | cccc23c7-8427-4f53-ad12-b6a63eb452b3 | Deny |
| Audit VMs without disaster recovery configured | 0015ea4d-51ff-4ce3-8d8c-f3f8f0179a56 | Audit |
| Storage accounts should use customer-managed keys | 6fac406b-40ca-413b-bf8e-0bf964659c25 | Audit |

## Custom Policy Definitions

When built-in policies do not meet requirements, create custom definitions. Definitions are stored at management group or subscription scope.

```bash
# Create a custom policy definition from a JSON file
az policy definition create \
  --name "deny-non-approved-vm-images" \
  --display-name "Deny non-approved VM images" \
  --description "Ensures only approved marketplace images are used" \
  --rules policy-rules.json \
  --params policy-params.json \
  --mode Indexed \
  --subscription <subscription-id>

# Create at management group scope
az policy definition create \
  --name "require-diagnostics-storage" \
  --display-name "Require diagnostic settings for storage accounts" \
  --rules diag-rules.json \
  --mode Indexed \
  --management-group <mg-id>

# List custom policy definitions
az policy definition list \
  --query "[?policyType=='Custom'].{Name:displayName, ID:name, Mode:mode}" \
  --output table

# Update a custom policy definition
az policy definition update \
  --name "deny-non-approved-vm-images" \
  --rules updated-policy-rules.json

# Delete a custom policy definition
az policy definition delete \
  --name "deny-non-approved-vm-images"
```


```text title="Expected output"
{
  "id": "/subscriptions/12345678-1234-1234-1234-123456789012/providers/Microsoft.Authorization/policyDefinitions/deny-non-approved-vm-images",
  "name": "deny-non-approved-vm-images",
  "displayName": "Deny non-approved VM images",
  "description": "Ensures only approved marketplace images are used",
  "mode": "Indexed",
  "type": "Microsoft.Authorization/policyDefinitions"
}
{
  "id": "/providers/Microsoft.Management/managementGroups/mg-prod-001/providers/Microsoft.Authorization/policyDefinitions/require-diagnostics-storage",
  "name": "require-diagnostics-storage",
  "displayName": "Require diagnostic settings for storage accounts",
  "mode": "Indexed",
  "type": "Microsoft.Authorization/policyDefinitions"
}
Name                                          ID                              Mode
----------------------------------------------  --------------------------------  -------
Deny non-approved VM images                   deny-non-approved-vm-images     Indexed
Require diagnostic settings for storage...    require-diagnostics-storage     Indexed
{
  "id": "/subscriptions/12345678-1234-1234-1234-123456789012/providers/Microsoft.Authorization/policyDefinitions/deny-non-approved-vm-images",
  "name": "deny-non-approved-vm-images",
  "displayName": "Deny non-approved VM images",
  "mode": "Indexed",
  "type": "Microsoft.Authorization/policyDefinitions"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `File not found: policy-rules.json` | Verify the JSON file exists in the current working directory or provide the absolute file path with the `--rules` parameter. |
    | `InvalidPolicyDefinitionName: Policy definition 'deny-non-approved-vm-images' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `AuthorizationFailed: The client does not have permission to perform action 'Microsoft.Authorization/policyDefinitions/write'` | Ensure your Azure account has the Policy Contributor or Owner role at the subscription or management group scope. |
## Policy Effects

The effect defines what happens when a resource is evaluated and does not comply.

| Effect | Behaviour | Remediation |
|---|---|---|
| `Audit` | Marks non-compliant; no blocking | Manual |
| `AuditIfNotExists` | Audits if a related resource is missing | Manual |
| `Deny` | Blocks the create/update operation | N/A (preventive) |
| `DeployIfNotExists` | Deploys a related resource if missing | Automatic via task |
| `Modify` | Adds, updates, or removes properties/tags | Automatic via task |
| `Disabled` | Policy is inactive | N/A |
| `Append` | Adds fields to the resource request | N/A |

## Policy Rule Structure

A minimal deny policy rule:

```json
{
  "if": {
    "allOf": [
      {
        "field": "type",
        "equals": "Microsoft.Compute/virtualMachines"
      },
      {
        "field": "location",
        "notIn": "[parameters('allowedLocations')]"
      }
    ]
  },
  "then": {
    "effect": "deny"
  }
}
```

## Evaluating Compliance

```bash
# Trigger a compliance scan (on-demand)
az policy state trigger-scan \
  --subscription <subscription-id>

# List non-compliant resources for a specific policy
az policy state list \
  --filter "policyDefinitionName eq '<definition-name>' and complianceState eq 'NonCompliant'" \
  --output table

# Summarise compliance by policy assignment
az policy state summarize \
  --subscription <subscription-id> \
  --query "value[0].policyAssignments[].{Policy:policyAssignmentId, NonCompliant:results.nonCompliantResources}" \
  --output table
```


```text title="Expected output"
Scan request accepted. Scan ID: scan-20240215-4a7c9e2f
Compliance evaluation in progress...

Name                          Resource Group        Policy Definition Name              Compliance State
-----------------------------  --------------------  ----------------------------------  ------------------
storage-prod-001              rg-prod-eastus        Require HTTPS for Storage Accounts  NonCompliant
vm-legacy-db-02               rg-legacy-westus      Enforce Encryption at Rest          NonCompliant
keyvault-dev-shared           rg-dev-centralus      Require Key Vault Soft Delete       NonCompliant

Policy                                                    NonCompliant
----------------------------------------------------------  --------------
/subscriptions/a1b2c3d4-e5f6-7890-abcd-ef1234567890/...  3
/subscriptions/a1b2c3d4-e5f6-7890-abcd-ef1234567890/...  7
/subscriptions/a1b2c3d4-e5f6-7890-abcd-ef1234567890/...  0
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The subscription '<subscription-id>' could not be found.` | Replace `<subscription-id>` with a valid subscription ID from `az account list`. |
    | `No policy assignments found for the given filter criteria.` | Verify the policy definition name matches exactly using `az policy definition list --query "[].displayName"` and check that the policy is assigned to the subscription. |
## Azure Policy Evaluation Flow

```d2
direction: down

req: "Request to create or update a resource" {shape: rectangle}
scope: "Find the assignments that apply\nExcluded and exempt resources aren't evaluated" {shape: rectangle}
change: "append and modify are evaluated\nThey can change the request" {shape: rectangle}
deny: "Does a deny policy match?" {shape: diamond}
blocked: "The request is blocked" {shape: rectangle}
audit: "audit is evaluated\nA match is logged, not blocked" {shape: rectangle}
provider: "The resource provider handles the request" {shape: rectangle}
ok: "Did it return a success code?" {shape: diamond}
stop: "The checks below don't run" {shape: rectangle}
related: "auditIfNotExists and deployIfNotExists are evaluated" {shape: rectangle}

req -> scope -> change -> deny
deny -> blocked: "Yes"
deny -> audit: "No"
audit -> provider -> ok
ok -> related: "Yes"
ok -> stop: "No"
```

*Simplified for Azure Resource Manager modes. It leaves out `disabled`, `manual` and `denyAction`. `deployIfNotExists` runs after a delay that can be set. Existing resources that don't comply aren't fixed automatically; they need a remediation task. Sources: [Microsoft: effects and evaluation order](https://learn.microsoft.com/azure/governance/policy/concepts/effect-basics#order-of-evaluation), [compliance states](https://learn.microsoft.com/azure/governance/policy/concepts/compliance-states) and [deployIfNotExists](https://learn.microsoft.com/azure/governance/policy/concepts/effect-deploy-if-not-exists).*


## Policy Lifecycle Management

| Stage | Activity |
|---|---|
| Design | Define scope, effect, parameters, and test in sandbox |
| Deploy as Audit | Baseline non-compliance without blocking operations |
| Remediate | Fix existing non-compliant resources |
| Switch to Deny/Modify | Enforce going forward after remediation sprint |
| Review quarterly | Check for new built-in policies; retire outdated custom policies |
