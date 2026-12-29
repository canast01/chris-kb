---
tags:
  - windows
  - security
description: "Active Directory access control: admin tiers, separate admin accounts, delegation, admin groups, AdminSDHolder and local administrator passwords."
---
# Active Directory — Access Control

<div class="kb-summary">
Keep the strongest accounts away from everyday computers, and give each team only the rights it needs.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
a0: "Tier 0 admin account"
p0: "Tier 0 admin workstation"
t0: "Tier 0: DCs, AD CS, Entra Connect"
a1: "Tier 1 admin account"
p1: "Admin workstation or jump server"
t1: "Tier 1: servers and applications"
a2: "Helpdesk account"
t2: "Tier 2: user devices"
a0 -> p0
p0 -> t0: "Only way in"
a1 -> p1
p1 -> t1: "Only way in"
a2 -> t2
```

DC means domain controller. AD CS is Microsoft's certificate service.

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** Domain Admin to change the setup
- **Changes:** a wrong logon rule can lock out every administrator. Test it on one OU first, and keep an emergency account that it doesn't cover
- **Names:** replace anything in `<angle brackets>` with your own value

## Split Your Admins into Tiers

An attacker who takes over a normal PC can steal the logins used on it. Tiers stop a stolen login from reaching the DCs.

| Tier | What's in it |
|---|---|
| 0 | DCs, AD CS, Entra Connect, and **anything that can control them**, such as their hosts and backups |
| 1 | Servers and business applications |
| 2 | User devices and the helpdesk |

- Each administrator has a **separate account for each tier**, plus a normal one for email
- Tier 0 accounts only log in to tier 0
- Tier 0 work is done from a dedicated workstation, without email or web browsing

Microsoft's newer [enterprise access model](https://learn.microsoft.com/en-us/security/privileged-access-workstations/privileged-access-access-model) builds on this and adds the cloud.

## Block Logins to Lower Tiers

Make a policy for the server and workstation OUs. In **Computer Configuration > Policies > Windows Settings > Security Settings > Local Policies > User Rights Assignment**, add your tier 0 groups to:

- Deny log on locally
- Deny log on through Remote Desktop Services
- Deny access to this computer from the network
- Deny log on as a batch job
- Deny log on as a service

First, find any service or task that runs as Domain Admin, because it would stop. **Don't link this policy to the Domain Controllers OU.**

## Keep Admin Groups Small

- `Enterprise Admins` and `Schema Admins`: empty, except during a change that needs them
- `Domain Admins`: only people who manage DCs, using their tier 0 account
- `Account Operators`, `Server Operators`, `Print Operators`: empty. They can do more than their names suggest
- `Backup Operators`: only your backup team. Its members can read the whole AD database
- `DnsAdmins`: treat it as tier 0

Use the [admin report](../operations/scripts.md#who-is-an-administrator) every month.

## Give a Team Only What It Needs

Example: let the helpdesk reset passwords in one OU.

1. Create a group for that right
2. In **Active Directory Users and Computers**, right-click the OU and choose **Delegate Control**
3. Pick the group, then **Reset user passwords and force password change at next logon**
4. Check the result:

    ```cmd
    dsacls "<ou_DN>"
    ```

5. Test it with a helpdesk account, inside and outside the OU

Never delegate rights over tier 0 accounts, or on the top of the domain.

## Why Delegated Rights Disappear

AD resets the permissions on members of the admin groups about every 60 minutes. It copies them from an object called `AdminSDHolder`. That's a protection, so don't turn it off.

An account that **used to be** an admin can keep the locked permissions:

```powershell
Get-ADUser -LDAPFilter "(adminCount=1)" -Properties adminCount, MemberOf |
  Select-Object SamAccountName, Enabled, MemberOf
```

If it's no longer in any admin group, clear `adminCount` and turn on inheritance under **Security > Advanced**.

## Use Windows LAPS

[Windows LAPS](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview) gives every computer its own local administrator password, and changes it by itself. It can also look after the DSRM password on DCs.

1. Prepare AD once. **This changes the schema, and you can't undo it:**

    ```powershell
    Update-LapsADSchema
    ```

2. Let the computers save their own password:

    ```powershell
    Set-LapsADComputerSelfPermission -Identity "<ou_DN>"
    ```

3. Turn it on with Group Policy, first for a test OU
4. Check who can read the passwords:

    ```powershell
    Find-LapsADExtendedRights -Identity "<ou_DN>"
    ```

## Verify

- A tier 0 account can't log in to a normal server or PC
- Every name in the admin groups has an owner and a reason
- The emergency account works, and an alert fires when someone uses it

## See also

- [Active Directory — Authentication](authentication.md)
- [Active Directory — Hardening](hardening.md)
- [Least-privilege admin (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/implementing-least-privilege-administrative-models)
