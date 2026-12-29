---
tags:
  - windows
  - operations
description: "Active Directory command reference: repadmin, dcdiag, nltest, netdom, w32tm and the ActiveDirectory PowerShell module."
---
# Active Directory CLI Reference

<div class="kb-summary">
The everyday Active Directory commands, and which ones change something.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
q: "What do you need to check?" {shape: diamond}
a: "repadmin"
b: "dcdiag"
c: "nltest"
d: "w32tm"
e: "PowerShell"
q -> a: "Replication"
q -> b: "DC health"
q -> c: "Which DC is used"
q -> d: "Time"
q -> e: "Users and groups"
```

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** any domain user can run most of the read commands. `dcdiag` needs an administrator
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle brackets>` with your own value

## Install the Tools

On Windows 11:

```powershell
Add-WindowsCapability -Online -Name "Rsat.ActiveDirectory.DS-LDS.Tools~~~~0.0.1.0"
```

On Windows Server:

```powershell
Install-WindowsFeature RSAT-AD-Tools
```

## Replication

```cmd
repadmin /replsummary
repadmin /showrepl <dc>
repadmin /showrepl * /errorsonly
repadmin /queue <dc>
```

These only read. `repadmin /syncall <dc> /AdeP` sends that DC's changes to all the others now. Use it after a fix, not as the fix.

## DC Health

```cmd
dcdiag /s:<dc>
dcdiag /s:<dc> /test:dns /v
dcdiag /e /q
```

`/e` checks every DC in the forest, so it can take a long time. `/q` shows only errors.

## Find a DC

```cmd
nltest /dsgetdc:<domain>
nltest /dclist:<domain>
nltest /dsgetsite
```

If a computer uses a DC that's far away, check that its subnet is in **Active Directory Sites and Services**.

## Check the Computer's Trust

```powershell
Test-ComputerSecureChannel -Verbose
```

`True` is good. To fix it, see [The trust relationship failed](../troubleshooting/common-issues.md#the-trust-relationship-failed).

## Time

```cmd
w32tm /query /status
w32tm /query /source
w32tm /monitor
```

## Users, Groups and Computers

```powershell
Get-ADUser <user> -Properties LockedOut, PasswordLastSet, LastLogonDate, MemberOf
Get-ADGroupMember <group> | Select-Object Name, objectClass
Search-ADAccount -LockedOut | Select-Object Name, SamAccountName
Get-ADComputer <computer> -Properties OperatingSystem, LastLogonDate
```

- `LastLogonDate` can be up to about two weeks behind
- `Get-ADGroupMember -Recursive` shows only the people and computers inside nested groups. It leaves out the nested groups themselves

Every group a user is in, including nested ones:

```powershell
$dn = (Get-ADUser <user>).DistinguishedName
Get-ADGroup -LDAPFilter "(member:1.2.840.113556.1.4.1941:=$dn)" | Select-Object Name, GroupScope
```

## The Domain

```powershell
Get-ADDomain | Select-Object DNSRoot, DomainMode, PDCEmulator, RIDMaster, InfrastructureMaster
Get-ADForest | Select-Object Name, ForestMode, SchemaMaster, DomainNamingMaster
Get-ADDomainController -Filter * | Select-Object Name, Site, IPv4Address, OperatingSystem, IsGlobalCatalog
Get-ADTrust -Filter * | Select-Object Name, Direction, TrustType
```

## Group Policy

```cmd
gpresult /h <file>.html
gpupdate
```

Open the report in a browser. It shows which policy set each value, and which policies didn't apply and why.

## Commands That Change Things

| Command | What it does |
|---|---|
| `Unlock-ADAccount <user>` | Unlocks the account |
| `Set-ADAccountPassword <user> -Reset` | Sets a new password. It asks you for it |
| `Disable-ADAccount <user>` | Stops new logins |
| `Remove-ADUser <user>` | **Deletes the user.** Disable the account first, and wait |

Add `-WhatIf` to see what a PowerShell command would do.

## Verify

- You're connected to the right domain
- After a change, the same value shows on another DC. Add `-Server <dc>` to check

## See also

- [Active Directory — Procedures](procedures.md)
- [Active Directory — Scripts](scripts.md)
- [ActiveDirectory module (microsoft.com)](https://learn.microsoft.com/en-us/powershell/module/activedirectory/)
