---
tags:
  - operations
  - security
  - access-review
description: "Export Active Directory and Linux access, review admin groups, disable unused accounts safely, and keep proof."
---
# Access Review: Procedures

<div class="kb-summary">
How to run an access review: export the access, get decisions, remove what is not needed and prove it.

*Applies to: Active Directory on Windows Server 2016 and later, and Linux servers*
</div>

## Before you begin

- **Access:** an account allowed to read Active Directory, on a computer with the Active Directory PowerShell module. Changes need more rights
- **Safe steps:** exports only read. Disabling, moving or removing accounts needs an approved change
- **Way back:** check that the Active Directory Recycle Bin is on **before** you delete anything. It is off by default, and it can't bring back objects deleted before it was turned on
- **Emergency account:** make sure it works, and that nobody removes it by mistake

```powershell
# Is the Recycle Bin on? An empty EnabledScopes means no.
Get-ADOptionalFeature -Filter 'Name -like "Recycle Bin*"' | Select-Object Name, EnabledScopes
```

Create one folder for the review, on a location that only the review team can read:

```powershell
$dir = 'D:\AccessReview\2026-Q4'
New-Item -ItemType Directory -Path $dir
```

## The Order of Work

```d2
direction: down
a: "1. Export users and groups.\nThis only reads"
b: "2. Reviewers decide:\nadmin groups, service accounts,\nunused accounts, Linux"
c: "Is there an approved change?" {shape: diamond}
d: "3. Disable or remove the access"
e: "Wait. Change nothing"
f: "4. Export again and compare"
g: "5. Store the proof"
a -> b
b -> c
c -> d: yes
c -> e: no
d -> f
f -> g
```

## Export the Users

```powershell
Get-ADUser -Filter * -Properties LastLogonDate, PasswordLastSet, whenCreated, Description, MemberOf |
  Select-Object Name, SamAccountName, Enabled, LastLogonDate, PasswordLastSet, whenCreated, Description,
    @{n='Groups'; e={ ($_.MemberOf | ForEach-Object { ($_ -split '(?<!\\),')[0] -replace '^CN=' }) -join '; ' }} |
  Export-Csv "$dir\users.csv" -NoTypeInformation -Encoding UTF8
```

`MemberOf` shows direct groups only. It leaves out the primary group, which is normally Domain Users, and groups inside other groups.

## Export the Groups

```powershell
Get-ADGroup -Filter 'GroupCategory -eq "Security"' | ForEach-Object {
  $g = $_
  try {
    Get-ADGroupMember -Identity $g -ErrorAction Stop |
      Select-Object @{n='Group'; e={$g.SamAccountName}}, Name, SamAccountName, objectClass
  } catch { Write-Warning "$($g.SamAccountName): $($_.Exception.Message)" }
} | Export-Csv "$dir\groups.csv" -NoTypeInformation -Encoding UTF8
```

Read every warning. A group that failed is **missing from the file**, so review it by hand. This can happen when a group has members from another forest.

Compare with the last review. Include the group, or you will miss someone who moved between groups:

```powershell
$old = Import-Csv 'D:\AccessReview\2026-Q3\groups.csv'
$new = Import-Csv "$dir\groups.csv"
Compare-Object $old $new -Property Group, SamAccountName | Sort-Object Group
# =>  added since last time      <=  removed since last time
```

## Review the Admin Groups

Look at each group twice. The first command shows groups inside the group. The second shows the people at the end.

```powershell
foreach ($g in 'Domain Admins','Enterprise Admins','Schema Admins','Administrators','Account Operators','Backup Operators','Server Operators') {
  "== $g : direct members";  Get-ADGroupMember $g | Select-Object Name, SamAccountName, objectClass
  "== $g : everyone inside"; Get-ADGroupMember $g -Recursive | Select-Object Name, SamAccountName, objectClass
}
```

Enterprise Admins and Schema Admins exist only in the first (root) domain of the forest. Run it there too.

1. Compare the names with your approved list.
2. If someone isn't on the list, **don't remove them yet**. The list could be wrong, the account could be the emergency account, or this could be an attack. Tell the Active Directory and security teams **straight away**, and keep the logs. If it could be an attack, the security team leads.
3. For any other change, get approval first. Make sure another administrator **and** the emergency account can sign in.
4. Check that each person uses a separate admin account, not their everyday one.

Accounts that were once in a protected admin group keep a mark called `adminCount`. It doesn't prove they are an admin today, but it tells you where to look:

```powershell
Get-ADUser -Filter 'adminCount -eq 1' -Properties adminCount | Select-Object Name, SamAccountName, Enabled
```

## Review the Service Accounts

```powershell
Get-ADUser -Filter * -SearchBase 'OU=Service Accounts,DC=corp,DC=example,DC=com' -Properties PasswordLastSet, PasswordNeverExpires, LastLogonDate, Description, ServicePrincipalNames |
  Select-Object Name, SamAccountName, Enabled, PasswordLastSet, PasswordNeverExpires, LastLogonDate, Description,
    @{n='SPNs'; e={ $_.ServicePrincipalNames -join '; ' }} |
  Export-Csv "$dir\service-accounts.csv" -NoTypeInformation -Encoding UTF8

# Managed service accounts. Windows changes their passwords for you.
Get-ADServiceAccount -Filter * | Select-Object Name, Enabled
```

Ask the owner of each one: is it still used, where, and does it need every group it is in? Service accounts can also hide among normal users, so ask application owners what they use.

An old password on a service account is a risk, but **don't just change it**. Every service that uses it will stop working until it has the new one. Plan it with the owner.

## Find Unused Accounts

This includes accounts that have **never** signed in, and leaves out accounts that are less than 90 days old:

```powershell
$cutoff = (Get-Date).AddDays(-90)
Get-ADUser -Filter 'Enabled -eq $true' -Properties LastLogonDate, whenCreated, PasswordLastSet, Description |
  Where-Object { $_.whenCreated -lt $cutoff -and ($null -eq $_.LastLogonDate -or $_.LastLogonDate -lt $cutoff) } |
  Select-Object Name, SamAccountName, LastLogonDate, PasswordLastSet, whenCreated, Description, @{n='Decision'; e={''}} |
  Export-Csv "$dir\unused.csv" -NoTypeInformation -Encoding UTF8
```

!!! warning "The list is a question, not an answer"
    `LastLogonDate` can be up to about 14 days behind. The list can also hold people on long leave, service accounts that run once a year, and the emergency account. Ask the manager or owner about every line.

Write `Disable` in the **Decision** column only for accounts that someone approved.

## Disable the Approved Accounts

Save what each account had, so you can put it back:

```powershell
$approved = Import-Csv "$dir\unused.csv" | Where-Object Decision -eq 'Disable'
$approved | ForEach-Object { Get-ADUser $_.SamAccountName -Properties MemberOf, Description } |
  Select-Object SamAccountName, DistinguishedName, Description, @{n='MemberOf'; e={ $_.MemberOf -join '|' }} |
  Export-Csv "$dir\before-disable.csv" -NoTypeInformation -Encoding UTF8

# Practice run. Nothing changes.
$approved | ForEach-Object { Disable-ADAccount -Identity $_.SamAccountName -WhatIf }
```

Read the practice run line by line. If every name is right, run the last line again without `-WhatIf`. To undo it:

```powershell
Enable-ADAccount -Identity <SamAccountName>
```

Keep the account disabled for the time your policy sets, and only then delete it. Moving accounts to another OU can change the group policy they get and the syncs that include them, so check that first. Don't move every disabled account at once: some are disabled on purpose, such as `krbtgt` and Guest.

## When Someone Has Left and Still Has Access

Treat this as urgent. Tell the security team, then:

1. Disable the account: `Disable-ADAccount -Identity <SamAccountName>`.
2. **Disabling doesn't sign them out.** A signed-in user stays signed in. End their sessions on servers, VPN and remote desktop.
3. If the account syncs to Microsoft Entra ID, block it there too and use **Revoke sessions**. Cloud apps can still work until their current token runs out.
4. Change every shared password and key that the person knew.
5. Ask the security team to check what the account did since the leaving date.

## Review Linux Accounts

```bash
# Local accounts that can sign in
awk -F: '($3>=1000 || $3==0) && $7 !~ /(nologin|false)$/ {print $1, $3, $7}' /etc/passwd

# More than one account with user ID 0 is a serious warning sign
awk -F: '$3==0 {print $1}' /etc/passwd

# Members of the usual admin groups
getent group wheel sudo

# What one user can run as root
sudo -l -U <username>

# SSH keys also give access. List the files that hold them
sudo find /root /home -name authorized_keys -type f
```

`/etc/passwd` shows local accounts only. Users from Active Directory or LDAP are controlled by the server's access rules, so check those too, for example `realm list` or the `access_provider` settings in `/etc/sssd/sssd.conf`.

## Store the Proof

1. Run the exports again after the changes, and compare them with the first ones.
2. Put these together: both exports, the decisions with names and dates, the change tickets, and any approved exceptions with an end date.
3. Make a list of file fingerprints, so you can show later that nothing changed. Store it somewhere else:

```powershell
Get-ChildItem $dir -File | Get-FileHash -Algorithm SHA256 | Export-Csv 'D:\AccessReview\2026-Q4-hashes.csv' -NoTypeInformation
```

How long to keep it is set by your policy, contracts and local law. Ask your compliance team.

## Verify

- [ ] The new export no longer shows the removed access
- [ ] Every line in the lists has a decision and a name
- [ ] Every group that gave a warning was checked by hand
- [ ] Admins and the emergency account can still sign in
- [ ] No application owner has reported a broken service

## See also

- [Access Review](../index.md)
- [Access Review FAQ](faq.md)
- [Active Directory Procedures](../../../compute/windows-server/active-directory/operations/procedures.md)
- [Active Directory Backup and Restore](../../../compute/windows-server/active-directory/operations/backup-restore.md)
