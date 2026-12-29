---
tags:
  - windows
  - operations
description: "An Active Directory health check: replication, DC services, DNS, SYSVOL, time, backups and event logs, with what a good result looks like."
---
# Active Directory — Health Checks

<div class="kb-summary">
A short daily check of Active Directory, what good looks like, and where to go if a check fails.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
a: "Replication works"
b: "Every DC is healthy"
c: "SYSVOL and DNS work"
d: "Time is right"
e: "Backups are recent"
q: "Did all of them pass?" {shape: diamond}
f: "Write down the date"
g: "Open the common issues page"
a -> b
b -> c
c -> d
d -> e
e -> q
q -> f: "Yes"
q -> g: "No"
```

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** an account that can log in to a domain controller (DC) as an administrator
- **Changes:** every check here only reads
- **Names:** replace anything in `<angle brackets>` with your own value

## Run This Routine

**1. Does replication work?**

```cmd
repadmin /replsummary
repadmin /showrepl * /errorsonly
```

**2. Is every DC healthy?**

```cmd
dcdiag /e /q
```

No output means that it found no errors. Some errors come from old event log entries, so check the time.

**3. Are the services running?** Do this for each DC:

```powershell
Invoke-Command -ComputerName <dc> {
  Get-Service NTDS, ADWS, Netlogon, KDC, W32Time, DFSR | Select-Object Name, Status
}
```

**4. Are SYSVOL and NETLOGON shared?**

```powershell
Get-ADDomainController -Filter * | ForEach-Object {
  [pscustomobject]@{
    DC       = $_.HostName
    SYSVOL   = Test-Path "\\$($_.HostName)\SYSVOL"
    NETLOGON = Test-Path "\\$($_.HostName)\NETLOGON"
  }
}
```

**5. Does DNS work?**

```powershell
Resolve-DnsName -Type SRV "_ldap._tcp.dc._msdcs.<domain>"
```

You should see every DC, and no DC that's gone.

**6. Is the time right?**

```cmd
w32tm /monitor
```

**7. Are the backups recent?**

```cmd
repadmin /showbackup *
```

**8. Are there new errors?**

```powershell
Get-WinEvent -ComputerName <dc> -FilterHashtable @{
  LogName = 'Directory Service', 'DFS Replication', 'DNS Server'
  Level = 1, 2; StartTime = (Get-Date).AddDays(-1)
} | Select-Object TimeCreated, ProviderName, Id, Message
```

"No events were found" is good.

## What Good Looks Like

| Check | Good | If not |
|---|---|---|
| Replication | 0 failures, and the largest delta fits your schedule | [Replication fails](../troubleshooting/common-issues.md#replication-fails) |
| Services | All `Running` | Read the event log before you restart one |
| SYSVOL | `True` for every DC | [Group Policy doesn't apply](../troubleshooting/common-issues.md#group-policy-doesnt-apply) |
| Time | Far less than 5 minutes apart. Kerberos stops working at 5 | [The time is wrong](../troubleshooting/common-issues.md#the-time-is-wrong) |
| Backups | Less than a day old on two DCs | [Back up a DC](backup-restore.md#back-up-a-dc) |

!!! warning "Don't let a broken DC wait"
    A DC that can't replicate for longer than the tombstone lifetime, usually 180 days, can bring deleted objects back. Microsoft says to push hard for a fix at half of that time.

## Weekly: Look at the Accounts

```powershell
'Domain Admins', 'Enterprise Admins', 'Schema Admins', 'Administrators' | ForEach-Object {
  $g = $_
  Get-ADGroupMember $g -Recursive | Select-Object @{n='Group';e={$g}}, Name, SamAccountName
}
```

Run it in the forest's root domain, because Enterprise Admins and Schema Admins only exist there. Ask about any name you don't expect. `Schema Admins` should normally be empty.

## Monthly: Check the Basics

- Every DC has this month's Windows update
- The [FSMO roles](procedures.md#move-the-fsmo-roles) are where you expect them
- No DC runs a Windows version that's out of support

## Verify

- Every check passed, or has an owner and a ticket
- You wrote down the date and the results

## See also

- [Active Directory — Procedures](procedures.md)
- [Active Directory — Scripts](scripts.md)
- [Active Directory — Common issues](../troubleshooting/common-issues.md)
