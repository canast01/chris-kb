---
tags:
  - security
  - mfa
description: "Microsoft Entra MFA deadlines: required MFA for Azure and admin portals, the end of the old MFA settings, and the retired MSOnline module."
---
# MFA — Changes to Know About

<div class="kb-summary">
The dates when Microsoft started to require MFA, and when old settings and tools stopped.

*Applies to: Microsoft Entra ID and Azure, public cloud*
</div>

## Before you begin

Microsoft rolls these out step by step, so your tenant can be later than the date shown. The page linked below shows how to check your own.

## The Changes

| Date | What changed | What to do |
|---|---|---|
| October 2024 | MFA required for the Azure portal, Entra admin center and Intune admin center | Every administrator needs MFA, **also emergency accounts** |
| February 2025 | The same for the Microsoft 365 admin center | The same |
| 2025 | The MSOnline and AzureAD PowerShell modules were retired | Change scripts to Microsoft Graph PowerShell |
| September 30, 2025 | Methods can no longer be managed in the old MFA and password reset policies | Use the **Authentication methods** policy |
| October 1, 2025 | MFA required to create, change or delete Azure resources with Azure CLI, Azure PowerShell, the mobile app, Terraform and similar tools, or the REST API. Tenants could ask to wait until July 1, 2026 | Move scripts from user accounts to managed identities or service principals |

## Does It Affect My Script?

```d2
direction: down
a: "Does the script change\nAzure resources?" {shape: diamond}
b: "Which account does it use?" {shape: diamond}
c: "Not affected"
d: "User account:\nneeds MFA, so the script stops"
e: "Managed identity or\nservice principal: not affected"
f: "Move it to a managed identity\nor service principal"
a -> c: "no, only reads"
a -> b: yes
b -> d
b -> e
d -> f
```

**Excluding an account in Conditional Access doesn't help here.** Microsoft's rule applies to all user accounts, including those you excluded from your own policies. Managed identities and service principals aren't affected.

## See also

- [Multi-Factor Authentication](index.md)
- [MFA Procedures](operations/index.md)
- [Microsoft: required MFA for Azure and admin portals](https://learn.microsoft.com/entra/identity/authentication/concept-mandatory-multifactor-authentication)
- [Microsoft: Authentication methods policy](https://learn.microsoft.com/entra/identity/authentication/concept-authentication-methods-manage)
