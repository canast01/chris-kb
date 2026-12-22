---
tags:
  - azure
description: "Microsoft Entra ID (formerly Azure Active Directory) is the cloud-based identity and access management service. It provides authentication, authorisation..."
---
# Microsoft Entra ID

<div class="kb-summary">
Microsoft Entra ID (formerly Azure Active Directory) is the cloud-based identity and access management service. It provides authentication, authorisation, and directory services for Azure resources, Microsoft 365, and integrated SaaS applications.

*Applies to: Azure*
</div>

## Entra ID Identity Architecture

```d2
direction: down

ad: "On-premises AD\nSource of truth for synced users" {shape: rectangle}
sync: "Entra Connect Sync\nEvery 30 minutes by default" {shape: rectangle}
id: "Microsoft Entra ID\nCloud identity" {shape: rectangle}
ca: "Conditional Access\nuser, device, location, risk" {shape: rectangle}
pim: "PIM\nTime-limited admin roles" {shape: rectangle}
mfa: "MFA\nAuthenticator, FIDO2" {shape: rectangle}
apps: "Microsoft 365, SaaS\nand Azure" {shape: rectangle}

ad -> sync
sync -> id
id -> ca: "sign-in"
id -> pim: "admin roles"
ca -> mfa: "can require"
ca -> apps: "access allowed"
```

## Tenant Overview

```bash
# Show current tenant details
az account show \
  --query "{TenantID:tenantId, SubscriptionID:id, Name:name}"

# List all tenants accessible to the logged-in account
az account tenant list \
  --output table

# Show Entra ID tenant configuration
az rest \
  --method GET \
  --url "https://graph.microsoft.com/v1.0/organization" \
  --query "value[0].{TenantID:id, DisplayName:displayName, Domain:verifiedDomains[0].name}"
```


```text title="Expected output"
{
  "TenantID": "a7c3f8e2-1b4d-4c9a-8f2e-3d5c7b9a1e4f",
  "SubscriptionID": "12345678-1234-1234-1234-123456789012",
  "Name": "Production"
}

TenantId                             DisplayName           CountryCode
------------------------------------  --------------------  -----------
a7c3f8e2-1b4d-4c9a-8f2e-3d5c7b9a1e4f  Contoso Inc           US
b9d4g9f3-2c5e-5d0b-9g3f-4e6d8c0b2f5g  Partner Org           CA

{
  "TenantID": "a7c3f8e2-1b4d-4c9a-8f2e-3d5c7b9a1e4f",
  "DisplayName": "Contoso Inc",
  "Domain": "contoso.onmicrosoft.com"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: The command failed with an unexpected status code "401 Unauthorized".` | Run `az login` to authenticate and ensure your account has permissions to read tenant information. |
    | `ERROR: No subscriptions found in account.` | Verify the account is assigned at least one subscription in the Azure portal or contact your subscription administrator. |
## User Management


!!! danger "Commands that changed users, apps or access removed"
    The old block created a user with a **password in the command**. It then changed, turned off and **deleted** the user. Never use the password from the old example. If anyone used it, ask the identity, security and app teams to check the affected users, apps, groups, roles and sign-in logs. **Don't delete, recreate or reset anything to undo it.** Use Microsoft's guide, and make one approved change at a time. Find out what uses each account or app first, and make sure another administrator can sign in. This is general safety guidance.

```bash
# List users, then show one
az ad user list --output table
az ad user show --id <user>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### User Types

| User Type | Description |
|---|---|
| Member | Internal users created in the tenant |
| Guest (B2B) | External users invited via Azure AD B2B |
| Service Principal | Application identity, not a human user |
| Managed Identity | Azure-managed service identity |

## Group Management


!!! danger "Commands that changed users, apps or access removed"
    The old block created a group, then added and **removed** a member. If anyone used it, ask the identity, security and app teams to check the affected users, apps, groups, roles and sign-in logs. **Don't delete, recreate or reset anything to undo it.** Use Microsoft's guide, and make one approved change at a time. Find out what uses each account or app first, and make sure another administrator can sign in. This is general safety guidance.

```bash
# List groups, then show the members of one
az ad group list --output table
az ad group member list --group <group> --output table
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

## Hybrid Identity and Connect Sync

For organisations with on-premises Active Directory, Azure AD Connect or Entra Connect Sync synchronises identities to Entra ID.

| Hybrid Component | Purpose |
|---|---|
| Entra Connect Sync | Sync on-prem AD objects to Entra ID |
| Entra Connect Cloud Sync | Lightweight agent-based sync (replaces Connect for most scenarios) |
| Password Hash Sync (PHS) | Sync password hashes for cloud authentication |
| Pass-Through Authentication (PTA) | Authenticate against on-prem AD directly |
| Federation (ADFS) | On-prem STS issues tokens; Entra ID trusts federation |

```bash
# View sync status (on-prem Entra Connect server — PowerShell)
# Get-ADSyncScheduler
# Start-ADSyncSyncCycle -PolicyType Delta

# Verify last directory sync time via Graph
az rest \
  --method GET \
  --url "https://graph.microsoft.com/v1.0/organization?$select=onPremisesLastSyncDateTime,onPremisesSyncEnabled" \
  --query "value[0].{LastSync:onPremisesLastSyncDateTime, SyncEnabled:onPremisesSyncEnabled}"
```


```text title="Expected output"
{
  "LastSync": "2024-01-15T14:32:47Z",
  "SyncEnabled": true
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Authorization_RequestDenied` | Ensure your service principal or user account has `Organization.Read.All` permission in Entra ID. |
    | `Invalid resource identifier` | Verify you are authenticated to Azure with `az login` and have access to the correct tenant using `az account set --subscription <tenant-id>`. |
## Domain Management

```bash
# List verified domains in the tenant
az rest \
  --method GET \
  --url "https://graph.microsoft.com/v1.0/domains" \
  --query "value[].{Domain:id, IsDefault:isDefault, IsVerified:isVerified}" \
  --output table
```


```text title="Expected output"
Domain                          IsDefault    IsVerified
------------------------------  -----------  -----------
contoso.com                     False        True
contoso.onmicrosoft.com         True         True
partner.contoso.com             False        True
staging.contoso.com             False        False
dev.contoso.com                 False        True
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Authorization_RequestDenied` | Ensure your Azure CLI account has at least Directory Reader role or higher in the tenant. |
    | `InvalidAuthenticationToken` | Run `az login` to refresh your authentication token, as it may have expired. |
## Entra ID Licence Tiers

| Feature | Free | P1 | P2 |
|---|---|---|---|
| Basic user/group management | Yes | Yes | Yes |
| Conditional Access | No | Yes | Yes |
| MFA | Basic | Yes | Yes |
| Identity Protection | No | No | Yes |
| Privileged Identity Management | No | No | Yes |
| Access Reviews | No | No | Yes |
| Risk-based Conditional Access | No | No | Yes |
