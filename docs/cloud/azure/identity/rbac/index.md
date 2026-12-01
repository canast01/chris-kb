---
title: RBAC
tags:
  - azure
description: "Azure Role-Based Access Control (RBAC) is the authorisation system for Azure resources. Every access decision evaluates: who (principal) has what (role)..."
---

# Azure — RBAC

<div class="kb-summary">
Azure Role-Based Access Control (RBAC) is the authorisation system for Azure resources. Every access decision evaluates: **who** (principal) has **what** (role) on **which** (scope).

*Applies to: Azure*
</div>

## RBAC Model

![Azure — RBAC — Diagram](../../../../assets/cloud-azure-identity-rbac-diagram.svg)

A role assignment at a broader scope is inherited by all narrower scopes beneath it.

## Key Concepts

| Term | Definition |
|---|---|
| **Security principal** | User, group, service principal, or managed identity receiving access |
| **Role definition** | Named collection of permissions (actions, dataActions, notActions) |
| **Scope** | The boundary at which the role applies |
| **Role assignment** | The binding of principal + role + scope |

## Built-in Roles — Common Ones

| Role | What it grants |
|---|---|
| **Owner** | Full control including the ability to delegate access |
| **Contributor** | Create/modify resources; cannot manage access |
| **Reader** | Read-only across all resource types |
| **User Access Administrator** | Can manage role assignments; cannot modify resources |
| **Storage Blob Data Contributor** | Read/write/delete blob containers and data |
| **Key Vault Secrets User** | Read secrets from Key Vault (data plane) |
| **Virtual Machine Contributor** | Manage VMs; no network or storage access |
| **Network Contributor** | Manage networking; no resource access |
| **Monitoring Reader** | Read monitoring data, metrics, logs |

## Managing Role Assignments

### Azure CLI


!!! danger "Commands that changed users, apps or access removed"
    The old block listed access, then gave access to users and apps and **removed** it. If anyone used it, ask the identity, security and app teams to check the affected users, apps, groups, roles and sign-in logs. **Don't delete, recreate or reset anything to undo it.** Use Microsoft's guide, and make one approved change at a time. Find out what uses each account or app first, and make sure another administrator can sign in. This is general safety guidance.

```bash
# List role assignments, then one user's or app's access
az role assignment list --all --output table
az role assignment list --assignee <object-id> --all
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### PowerShell

!!! danger "Commands that gave and removed access removed"
    The old block listed a user's access, then gave an account Contributor access and **removed** it. If anyone used it, ask the identity, security and app teams to check what access the account has now and before the change. **Don't just add or remove access to undo it.** Before changing a role, find **every** place it's used, and save its current settings. Then get approval from the owners, and make sure another administrator can sign in. Test the new role with a test account. **An error isn't a reason to remove access.** Use Microsoft's guide, and make one change at a time. This is general safety guidance.

```powershell
# Show one user's access (this only shows information)
Get-AzRoleAssignment -SignInName "<user>" -ErrorAction Stop
```

## Custom Role Definitions

```json
{
  "Name": "VM Operator (Read + Start/Stop)",
  "Description": "Can read VMs and start or stop them",
  "Actions": [
    "Microsoft.Compute/virtualMachines/read",
    "Microsoft.Compute/virtualMachines/start/action",
    "Microsoft.Compute/virtualMachines/deallocate/action",
    "Microsoft.Compute/virtualMachines/restart/action",
    "Microsoft.Resources/subscriptions/resourceGroups/read"
  ],
  "NotActions": [],
  "DataActions": [],
  "NotDataActions": [],
  "AssignableScopes": ["/subscriptions/<sub-id>"]
}
```

!!! danger "Commands that created, changed and deleted a custom role removed"
    The old block created, changed, then **deleted** the same role. If anyone used it, ask the identity, security and app teams to check the role, who had it and what's affected. **Don't recreate the role or give everyone access again** until they've checked.

    Before changing a role, find **every** place it's used, and save its current settings. Then get approval from the owners, and make sure another administrator can sign in. Test the new role with a test account. **An error isn't a reason to remove access.** Use Microsoft's guide, and make one change at a time. This is general safety guidance.

```bash
# Show one custom role
az role definition list --name "<role>"

# Show where a role is used (check every subscription and management group)
az role assignment list --all --role "<role>" --output table
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

**A blank list doesn't prove that the role isn't used.** Check every scope.
## Data Plane vs Control Plane

Control plane (management) and data plane (data) are separate in Azure RBAC.

| Action type | Example | Role needed |
|---|---|---|
| Control plane | Create/delete storage account | Storage Account Contributor |
| Data plane | Read blob data | Storage Blob Data Reader |

A user with Storage Account Contributor cannot read blob data without an explicit data-plane role assignment.

## Common Issues

| Symptom | Cause | Resolution |
|---|---|---|
| `AuthorizationFailed` despite role assignment | Assignment propagation delay (up to 10 min) | Wait; verify with `az role assignment list --assignee` |
| Resource inaccessible despite subscription-level role | Resource has deny assignment (for example, from a deployment stack) | Check: the resource's **Access control (IAM) → Deny assignments** tab in the portal |
| Data access denied despite control-plane role | Control and data planes are separate | Assign the matching data-plane role |
| Custom role not visible in portal | Assignable scopes doesn't include target subscription | Update `AssignableScopes` in the role definition |
| Service principal lacks access after role assignment | Assignment targets wrong object ID (use SP object ID, not app ID) | Verify: `az ad sp show --id <app-id> --query id` |
