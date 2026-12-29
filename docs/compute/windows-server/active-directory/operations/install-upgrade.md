---
tags:
  - windows
  - operations
description: "Move Active Directory to a newer Windows Server: check the functional level, add new domain controllers, retire old ones and raise the level."
---
# Active Directory — Install & Upgrade

<div class="kb-summary">
Move domain controllers to a newer Windows Server, one at a time, with a way back.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
a: "Check health and take backups"
b: "Add a new DC"
c: "Check that it replicates"
d: "Move the roles"
e: "Remove an old DC"
f: "Raise the functional level"
a -> b
b -> c
c -> d
d -> e
e -> f: "When all old DCs are gone"
```

DC means domain controller.

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** Domain Admin. The first new version also needs Enterprise Admin and Schema Admin
- **Changes:** get approval, agree on a time, and check that you have a recent backup of two domain controllers
- **Names:** replace anything in `<angle brackets>` with your own value

!!! warning "Windows Server 2016 is nearly out of support"
    Extended support ends on **12 January 2027**. Move any DC that still runs it.

## Check What You Need First

```powershell
Get-ADDomainController -Filter * | Select-Object Name, OperatingSystem
Get-ADDomain | Select-Object DomainMode
Get-ADForest | Select-Object ForestMode
```

| To add a DC on | The domain and forest must be at |
|---|---|
| Windows Server 2025 | The **2016** level or later |
| Windows Server 2019 or 2022 | The 2008 level or later, with SYSVOL on DFSR |

Then check that:

- the [health check](health-checks.md) is clean
- two DCs have a backup from today
- old apps, printers and storage can work with the new DCs. See [RC4](../security/encryption.md#kerberos-and-rc4) and [LDAP signing](../security/encryption.md#ldap-signing)

## Replace the DCs

Microsoft recommends adding new DCs and removing the old ones, instead of upgrading Windows on a DC.

1. [Add a new DC](procedures.md#add-a-dc) with the new version. This updates the schema for you the first time
2. Wait until it replicates, then run the health check
3. Point servers and DHCP at the new DC's DNS, if they use the old one's address
4. [Move the roles](procedures.md#move-the-fsmo-roles)
5. Turn the old DC off for a few days. **See what stops working**, then turn it on again
6. [Remove the old DC](procedures.md#remove-a-dc)
7. Repeat for the next one

Don't leave the old DC off for long. It has to replicate again before you remove it.

**You can't undo a schema update.** The only way back is a [forest recovery](backup-restore.md#if-every-dc-is-lost-or-attacked), so test it on a copy first.

## Move SYSVOL to DFSR

Only very old domains still need this. Check with:

```cmd
dfsrmig /getmigrationstate
```

If it says `Eliminated`, you're done. If not, follow [Microsoft's guide](https://learn.microsoft.com/en-us/windows-server/storage/dfs-replication/migrate-sysvol-to-dfsr) **one stage at a time**. Wait for every DC before each stage. You can't go back after the last one.

## Raise the Functional Level

There are no 2019 or 2022 levels. After 2016 comes **2025**, and every DC must run Windows Server 2025 for that.

```powershell
Set-ADDomainMode -Identity <domain> -DomainMode Windows2016Domain
Set-ADForestMode -Identity <forest> -ForestMode Windows2016Forest
```

Raise every domain first, then the forest. For the 2025 level, use `Windows2025Domain` and `Windows2025Forest`.

You [can lower a level again](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/lower-domain-forest-functional-levels) if you haven't used its new features. If you have any 2025 DCs, 2016 is the lowest you can go.

## Monthly Updates

1. Read the known problems for the update
2. Update one DC, and check it for a day
3. Update the others one at a time. **Never restart all the DCs together**

## Verify

- Every DC runs the version you planned, and `repadmin /replsummary` shows no failures
- Logins, Group Policy and DNS work at every site
- No server or DHCP scope points to a DC that's gone

## See also

- [Active Directory — Procedures](procedures.md)
- [Active Directory — Version history](../release-notes.md)
- [Raise the functional level (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/raise-domain-forest-functional-levels)
