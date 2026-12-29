---
tags:
  - windows
  - operations
description: "Active Directory PowerShell scripts: unused accounts, admin group report, password expiry, lockout source and Group Policy backup."
---
# Active Directory — Scripts

<div class="kb-summary">
Read-only reports for accounts, admin groups and lockouts, plus a Group Policy backup.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
a: "Run the report"
b: "Send it to the owners"
q: "Is the account still needed?" {shape: diamond}
c: "Write down who said so"
d: "Disable it, and wait"
a -> b
b -> q
q -> c: "Yes"
q -> d: "No"
```

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** a normal domain account for most reports. The lockout script needs the right to read the Security log on a domain controller
- **Changes:** these scripts only read AD. Some write a file on your computer. **Protect the files**, because they help an attacker
- **Names:** replace anything in `<angle brackets>` with your own value

## Accounts Nobody Uses

```powershell
$days = 90
Search-ADAccount -AccountInactive -TimeSpan (New-TimeSpan -Days $days) -UsersOnly |
  Where-Object Enabled |
  Select-Object Name, SamAccountName, LastLogonDate, DistinguishedName |
  Export-Csv .\unused-users.csv -NoTypeInformation
Search-ADAccount -AccountInactive -TimeSpan (New-TimeSpan -Days $days) -ComputersOnly |
  Where-Object Enabled |
  Select-Object Name, LastLogonDate, DistinguishedName |
  Export-Csv .\unused-computers.csv -NoTypeInformation
```

The last login date can be about two weeks behind. **Don't delete from this list.** Some service accounts and cluster names look unused, but aren't.

## Who Is an Administrator

```powershell
$groups = 'Domain Admins', 'Administrators', 'Account Operators', 'Backup Operators',
          'Server Operators', 'DnsAdmins', 'Group Policy Creator Owners'
$report = foreach ($g in $groups) {
  try {
    Get-ADGroupMember -Identity $g -Recursive -ErrorAction Stop |
      Select-Object @{n='Group';e={$g}}, Name, SamAccountName, objectClass
  } catch { Write-Warning "$g could not be read: $_" }
}
$report | Export-Csv .\admins.csv -NoTypeInformation
```

In the forest's root domain, add `Enterprise Admins` and `Schema Admins`.

## Passwords That Will Expire Soon

AD works out the date for each user, including any [fine-grained policy](procedures.md#set-stricter-password-rules-for-a-group):

```powershell
$until = (Get-Date).AddDays(14)
Get-ADUser -Filter 'Enabled -eq $true -and PasswordNeverExpires -eq $false' `
  -Properties 'msDS-UserPasswordExpiryTimeComputed', mail |
  Where-Object { $_.'msDS-UserPasswordExpiryTimeComputed' -gt 0 -and
                 $_.'msDS-UserPasswordExpiryTimeComputed' -lt [long]::MaxValue } |
  Select-Object SamAccountName, mail,
    @{n='Expires';e={[datetime]::FromFileTime($_.'msDS-UserPasswordExpiryTimeComputed')}} |
  Where-Object { $_.Expires -gt (Get-Date) -and $_.Expires -lt $until } |
  Sort-Object Expires
```

## Where an Account Gets Locked

Lockouts are recorded on the domain controller with the PDC emulator role:

```powershell
$user = '<user>'
$pdc  = (Get-ADDomain).PDCEmulator
Get-WinEvent -ComputerName $pdc -FilterHashtable @{
  LogName = 'Security'; Id = 4740; StartTime = (Get-Date).AddDays(-1)
} | Where-Object { $_.Properties[0].Value -eq $user } |
  Select-Object TimeCreated, @{n='Computer';e={$_.Properties[1].Value}}
```

`Computer` is where the wrong password came from. See [An account keeps locking](../troubleshooting/common-issues.md#an-account-keeps-locking).

## Accounts with Risky Settings

```powershell
Get-ADUser -Filter 'Enabled -eq $true' -Properties PasswordNeverExpires, PasswordNotRequired,
    DoesNotRequirePreAuth, TrustedForDelegation, ServicePrincipalNames |
  Where-Object { $_.PasswordNeverExpires -or $_.PasswordNotRequired -or
                 $_.DoesNotRequirePreAuth -or $_.TrustedForDelegation -or
                 $_.ServicePrincipalNames.Count -gt 0 } |
  Select-Object SamAccountName, PasswordNeverExpires, PasswordNotRequired,
    DoesNotRequirePreAuth, TrustedForDelegation, @{n='SPNs';e={$_.ServicePrincipalNames.Count}}
```

Users with SPNs are service accounts. Attackers can try to guess their passwords offline, so move them to a [gMSA](../security/authentication.md#service-accounts).

## Back Up All Group Policies

```powershell
$ErrorActionPreference = 'Stop'
$folder = Join-Path 'D:\GPO_Backups' (Get-Date -Format 'yyyy-MM-dd_HHmmss')
New-Item -ItemType Directory -Path $folder | Out-Null
$done = @(Backup-GPO -All -Path $folder)
$all  = @(Get-GPO -All)
if ($done.Count -ne $all.Count) { throw "Backed up $($done.Count) of $($all.Count) policies" }

Get-GPO -All | ForEach-Object {
  $x = [xml](Get-GPOReport -Guid $_.Id -ReportType Xml)
  [pscustomobject]@{ Policy = $_.DisplayName; Links = ($x.GPO.LinksTo.SOMPath -join '; ') }
} | Export-Csv (Join-Path $folder 'links.csv') -NoTypeInformation
```

`links.csv` matters because a restore doesn't bring the links back.

## Verify

- Check two or three rows of each report in **Active Directory Users and Computers**
- No warnings appeared while a script ran
- The files are in a folder that only administrators can open

## See also

- [Active Directory — Procedures](procedures.md)
- [Active Directory — CLI reference](cli-reference.md)
- [Active Directory — Health checks](health-checks.md)
