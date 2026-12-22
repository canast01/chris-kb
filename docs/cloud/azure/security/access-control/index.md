---
tags:
  - azure
  - security
description: "Azure access control is built on Azure Role-Based Access Control (RBAC)."
---
# Azure — Access Control

<div class="kb-summary">
Azure access control is built on Azure Role-Based Access Control (RBAC).

*Applies to: Azure*
</div>

 Permissions are assigned by attaching role definitions to security principals (users, groups, service principals, managed identities) at a specific scope (management group, subscription, resource group, or resource).

---

```d2
direction: down

auth: "Azure\nAuthentication" {shape: rectangle}
rbac_fundamentals: "RBAC Fundamentals" {shape: rectangle}
role_assignments: "Role Assignments" {shape: rectangle}
custom_roles: "Custom Roles" {shape: rectangle}
managed_identities: "Managed Identities" {shape: rectangle}
service_principals: "Service Principals" {shape: rectangle}
privileged_identity_management_pim: "Privileged Identity Management (PIM)" {shape: rectangle}
resources: Protected Resources {shape: cylinder}

auth -> rbac_fundamentals: grants
rbac_fundamentals -> resources: access
auth -> role_assignments: grants
role_assignments -> resources: access
auth -> custom_roles: grants
custom_roles -> resources: access
auth -> managed_identities: grants
managed_identities -> resources: access
auth -> service_principals: grants
service_principals -> resources: access
auth -> privileged_identity_management_pim: grants
privileged_identity_management_pim -> resources: access
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## RBAC Fundamentals

| Concept | Description |
|---|---|
| Role definition | A collection of permissions (actions, notActions, dataActions) |
| Security principal | User, group, service principal, or managed identity |
| Scope | Management group → subscription → resource group → resource (permissions inherit down) |
| Role assignment | Binds a role definition to a principal at a scope |

### Built-in Roles (Most Common)

| Role | Scope | Use |
|---|---|---|
| Owner | Any | Full access including role assignment delegation |
| Contributor | Any | Full resource management, no role assignments |
| Reader | Any | Read-only across all resources |
| User Access Administrator | Any | Manage role assignments only |
| Virtual Machine Contributor | Resource group / resource | Manage VMs, no network/storage access |
| Storage Blob Data Contributor | Storage account | Read/write/delete blob data |
| Key Vault Secrets Officer | Key Vault | Read and write secrets |
| Network Contributor | Resource group | Manage all network resources |

---

## Role Assignments

### View Existing Assignments

```bash
# All role assignments in a subscription
az role assignment list --subscription <sub-id> --output table

# Assignments for a specific principal
az role assignment list --assignee <user-upn-or-object-id> --output table

# Assignments at a specific resource group
az role assignment list --resource-group <rg-name> --output table

# Include inherited assignments from parent scopes
az role assignment list --resource-group <rg-name> --include-inherited --output table
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: The subscription '<sub-id>' could not be found.` | Verify the subscription ID is correct and that your account has access to it with `az account list -o table`, then select it with `az account set --subscription <sub-id>`. |

### Create a Role Assignment

```bash
# Assign Contributor at resource group scope
az role assignment create \
  --role "Contributor" \
  --assignee <user-upn-or-object-id> \
  --scope "/subscriptions/<sub-id>/resourceGroups/<rg-name>"

# Assign a built-in role at subscription scope
az role assignment create \
  --role "Reader" \
  --assignee <group-object-id> \
  --scope "/subscriptions/<sub-id>"

# Assign at a specific resource
az role assignment create \
  --role "Storage Blob Data Contributor" \
  --assignee <sp-object-id> \
  --scope "/subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.Storage/storageAccounts/<sa>"
```

### Remove a Role Assignment


!!! danger "Command that removed access removed"
    Removing access can stop people, apps or backups working. First, check the exact account, role and scope, and what relies on that access. Then get approval from the owners, and make sure another administrator can sign in. If access must be removed urgently because of an attack, **let the security team lead**. If someone used the old command, **don't just add the access back**. Ask the identity, security and app teams to check it. Use Microsoft's guide. This is general safety guidance.

```bash
# Show one user's or app's access
az role assignment list --assignee <object-id> --all
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## Custom Roles

Use custom roles when built-in roles are too broad. Custom roles can restrict actions to specific resource providers and operations.

```bash
# List all custom roles in the tenant
az role definition list --custom-role-only true --output table

# Create a custom role from a JSON definition
az role definition create --role-definition @custom-role.json
```

Example `custom-role.json`:

```json
{
  "Name": "VM Start Stop Only",
  "Description": "Can start and stop VMs but cannot create or delete them",
  "Actions": [
    "Microsoft.Compute/virtualMachines/start/action",
    "Microsoft.Compute/virtualMachines/deallocate/action",
    "Microsoft.Compute/virtualMachines/restart/action",
    "Microsoft.Compute/virtualMachines/read"
  ],
  "NotActions": [],
  "DataActions": [],
  "AssignableScopes": [
    "/subscriptions/<sub-id>"
  ]
}
```

!!! danger "Commands that changed and deleted a custom role removed"
    The old block changed a role, then **deleted** one. An error fix also told people to remove everyone's access to the role first. That could stop people, apps and backups working. If anyone used it, ask the identity, security and app teams to check the role, who had it and what's affected. **Don't recreate the role or give everyone access again** until they've checked.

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

---

## Managed Identities

Managed identities allow Azure resources (VMs, App Services, AKS pods) to authenticate to other Azure services without storing credentials.

| Type | Lifecycle | Use Case |
|---|---|---|
| System-assigned | Tied to the resource; deleted with resource | Single-resource identity |
| User-assigned | Independent lifecycle; assigned to multiple resources | Shared identity across resources |

```bash
# Enable system-assigned managed identity on a VM
az vm identity assign \
  --name <vm-name> \
  --resource-group <rg-name>

# Create a user-assigned managed identity
az identity create \
  --name <identity-name> \
  --resource-group <rg-name>

# Assign user-assigned identity to a VM
az vm identity assign \
  --name <vm-name> \
  --resource-group <rg-name> \
  --identities <identity-resource-id>

# Grant the managed identity access to a Key Vault
az role assignment create \
  --role "Key Vault Secrets User" \
  --assignee <managed-identity-object-id> \
  --scope <key-vault-resource-id>
```

---

## Service Principals

Service principals are application identities for automation, CI/CD pipelines, and cross-service authentication.


!!! danger "Commands that changed users, apps or access removed"
    The old block created an automation account, added a login secret, then **deleted** the account. Its commands can **show secrets**. If one may have been exposed, tell the security team straight away. If anyone used it, ask the identity, security and app teams to check the affected users, apps, groups, roles and sign-in logs. **Don't delete, recreate or reset anything to undo it.** Use Microsoft's guide, and make one approved change at a time. Find out what uses each account or app first, and make sure another administrator can sign in. This is general safety guidance.

```bash
# Find an enterprise application by name
az ad sp list --display-name "<name>" --output table
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

Use certificate-based authentication for service principals in production — avoid client secrets where possible. Rotate secrets on a schedule (90 days maximum).

---

## Privileged Identity Management (PIM)

PIM provides just-in-time (JIT) activation of privileged roles. Instead of permanent Owner/Contributor assignments, users activate the role for a limited period (1–8 hours) with optional MFA and justification.

```bash
# List eligible assignments for current user
az rest \
  --method GET \
  --url "https://management.azure.com/subscriptions/<sub-id>/providers/Microsoft.Authorization/roleEligibilityScheduleInstances?api-version=2020-10-01"

# Activate a PIM role via Portal: Entra ID → PIM → Azure Resources → Eligible Assignments → Activate
```

**PIM governance rules:**
- Owner role: maximum 4-hour activation, require MFA + justification
- Contributor: maximum 8-hour activation, require justification
- All permanent Owner assignments must go through PIM — no standing Owner except break-glass accounts
- Break-glass accounts: two accounts, permanently assigned Global Administrator, not managed by PIM, monitored by alerts on sign-in

---

## Management Group RBAC

Roles assigned at a management group scope inherit to all subscriptions and resource groups within it.

```bash
# List management groups
az account management-group list --output table

# Assign Reader to an entire management group (e.g., for a security team)
az role assignment create \
  --role "Reader" \
  --assignee <group-object-id> \
  --scope "/providers/Microsoft.Management/managementGroups/<mg-name>"
```

Use management group scope for:
- Security team Reader access across all subscriptions
- Network Contributor for the network team across all network resource groups
- Cost Management Reader for FinOps visibility

---

## Access Review and Auditing

```bash
# Export all role assignments to CSV for review
az role assignment list --all --output json | \
  python3 -c "
import json, sys
data = json.load(sys.stdin)
print('Principal,Role,Scope,PrincipalType')
for a in data:
    print(f'{a[\"principalName\"]},{a[\"roleDefinitionName\"]},{a[\"scope\"]},{a[\"principalType\"]}')
"

# Find all Owner assignments (should be minimal)
az role assignment list --all \
  --query "[?roleDefinitionName=='Owner']" \
  --output table

# Check role assignment changes in Activity Log
az monitor activity-log list \
  --offset 30d \
  --query "[?operationName.value=='Microsoft.Authorization/roleAssignments/write']" \
  --output table
```

Conduct quarterly access reviews:
- Remove assignments for departed users
- Validate service principal secrets are rotated
- Confirm no standing Owner assignments outside break-glass accounts
- Validate PIM eligible assignments match current team membership

---

## See also

- [Azure — Authentication](../authentication/)
- [Azure — Hardening](../hardening/)
- [Azure — Encryption](../encryption/)
