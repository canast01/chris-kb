---
tags:
  - azure
description: "Entra ID (Azure AD) groups are the primary mechanism for managing access at scale."
---
# Azure — Groups

<div class="kb-summary">
Entra ID (Azure AD) groups are the primary mechanism for managing access at scale.

*Applies to: Azure*
</div>

```d2
direction: down

powershell: "PowerShell" {shape: rectangle}
dynamic_membership_rules: "Dynamic Membership Rules" {shape: rectangle}
nested_groups: "Nested Groups" {shape: rectangle}
common_issues: "Common Issues" {shape: rectangle}

powershell -> dynamic_membership_rules: uses
dynamic_membership_rules -> nested_groups: uses
nested_groups -> common_issues: uses
```

## PowerShell

```powershell
# List groups
Get-AzADGroup | Select-Object DisplayName, Id, SecurityEnabled

# Create group
New-AzADGroup -DisplayName "storage-prod-readers" -MailNickname "storage-prod-readers" -SecurityEnabled

# Add member
Add-AzADGroupMember -TargetGroupObjectId <group-id> -MemberObjectId <user-id>

# List members
Get-AzADGroupMember -GroupObjectId <group-id>
```

## Dynamic Membership Rules

Dynamic groups evaluate rules against user attributes and update membership automatically.

```bash
# All users in a department
(user.department -eq "Engineering")

# Users by job title
(user.jobTitle -contains "Engineer")

# Country + company
(user.country -eq "AU") and (user.companyName -eq "Contoso")

# Custom extension attribute
(user.extensionAttribute1 -eq "prod-access")

# All guest users
(user.userType -eq "Guest")
```

```bash
# Create a dynamic security group (Microsoft Graph; needs Entra ID P1 licenses)
az rest --method post \
  --url "https://graph.microsoft.com/v1.0/groups" \
  --body '{
    "displayName": "dynamic-engineers",
    "mailNickname": "dynamic-engineers",
    "mailEnabled": false,
    "securityEnabled": true,
    "groupTypes": ["DynamicMembership"],
    "membershipRule": "(user.department -eq \"Engineering\")",
    "membershipRuleProcessingState": "On"
  }'
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/graph/api/group-post-groups
```

Dynamic group updates can take up to 24 hours after a rule or attribute change.

## Nested Groups

Security groups can be nested — a group can be a member of another group. Azure RBAC honours transitive membership.

```bash
# Add group-B as a member of group-A
az ad group member add \
  --group <group-A-object-id> \
  --member-id <group-B-object-id>
```

## Common Issues

| Symptom | Cause | Resolution |
|---|---|---|
| User not receiving access after being added | RBAC propagation delay (up to 10 min) | Wait; verify with `az ad group member check` |
| Dynamic group not updating | Rule evaluation delay or invalid rule syntax | Test rule in Entra Portal → Groups → Dynamic membership rules → Validate rules |
| Cannot assign group to Azure role | Group is not a security group (e.g., M365 group) | Recreate as security group |
| Transitive access not working | PIM eligible group memberships are not transitive | Activate eligible membership before relying on nested access |
| Group deletion didn't remove access immediately | Token caching — existing tokens remain valid until expiry | Wait for token TTL (typically 1 hour) |
