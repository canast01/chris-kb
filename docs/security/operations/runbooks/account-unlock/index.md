---
tags:
  - operations
  - security
  - runbook
description: "Unlock an Active Directory or Linux account safely: check who is asking, find what locked it, then unlock."
---
# Account Unlock Runbook

<div class="kb-summary">
How to unlock a user account safely, starting with verifying who is asking.

*Applies to: Active Directory on Windows Server 2016 and later. The Linux part is for RHEL 8, 9 and 10*
</div>

## Before you begin

- **Access:** the right to unlock accounts, and to read the Security log on the domain controllers
- **Stop and call the security team** if it is an admin or service account, if many accounts are locked, or if the user didn't cause it
- **Don't take passwords:** never ask for the user's password, and never send a new one by email or chat

| Item | Value |
|---|---|
| Risk | Low for a normal user. High if you unlock it for the wrong person |
| Effect | The user can sign in again. Nothing restarts |

## The Steps

```d2
direction: down
a: "1. Is this really the user?" {shape: diamond}
x: "Stop. Tell the security team"
b: "2. Is the account locked?" {shape: diamond}
y: "Expired, disabled or wrong password.\nThat is a different problem"
c: "3. What locked it?"
d: "Does it look like an attack?" {shape: diamond}
e: "4. Fix the cause"
f: "5. Unlock"
g: "6. Check it stays unlocked"
a -> x: no
a -> b: yes
b -> y: no
b -> c: yes
c -> d
d -> x: yes
d -> e: no
e -> f
f -> g
```

## Step 1: Check Who Is Asking

Attackers call help desks and pretend to be staff. A name, a job title or a caller ID proves nothing.

1. Use the identity check your company has approved.
2. If you call back, use the number in your **own** staff directory, not one the caller gives you.
3. If the person is in a hurry, wants the check skipped, or also asks for a new phone or MFA reset, slow down and get the security team.
4. Write in the ticket how you checked.

## Step 2: Check the Account

```powershell
Get-ADUser -Identity <username> -Properties LockedOut, Enabled, PasswordExpired, AccountExpirationDate, AccountLockoutTime |
  Select-Object SamAccountName, LockedOut, Enabled, PasswordExpired, AccountExpirationDate, AccountLockoutTime
```

If `LockedOut` is `False`, unlocking won't help. Look at the other columns, then at [Authentication Failures](../../../troubleshooting/authentication-failures/index.md).

## Step 3: Find What Locked It

Look for the lockout event on the domain controller with the PDC emulator role:

```powershell
$user = '<username>'
$pdc  = (Get-ADDomain).PDCEmulator
Get-WinEvent -ComputerName $pdc -FilterHashtable @{LogName='Security'; Id=4740; StartTime=(Get-Date).AddDays(-1)} |
  ForEach-Object {
    $d = @{}; ([xml]$_.ToXml()).Event.EventData.Data | ForEach-Object { $d[$_.Name] = $_.'#text' }
    [pscustomobject]@{ Time = $_.TimeCreated; User = $d.TargetUserName; Caller = $d.TargetDomainName }
  } | Where-Object User -eq $user
```

In this event, the calling computer is stored in the field named `TargetDomainName`. If there are no events, `Get-WinEvent` gives a "no events" error.

**Is the caller empty?** That can happen. Find the domain controller that counted the bad passwords. The count isn't shared between them, so ask each one:

```powershell
foreach ($dc in (Get-ADDomainController -Filter *).HostName) {
  Get-ADUser $user -Server $dc -Properties badPwdCount, LastBadPasswordAttempt |
    Select-Object @{n='Server'; e={$dc}}, badPwdCount, LastBadPasswordAttempt
}
```

Then look on that server for these events at the same time:

| Event | What it tells you |
|---|---|
| 4771 | Kerberos sign-in failed. Shows the **IP address** of the client. Code `0x18` means wrong password |
| 4776 | NTLM check. Shows the **name** of the workstation |

**Signs of an attack:** many accounts locked at once, a computer you don't know, an address from outside, or attempts at night when the user was asleep. Stop, keep the logs, and call the security team. Don't unlock.

## Step 4: Fix the Cause

If you skip this, the account locks again.

| Cause | Where to look |
|---|---|
| Old password on a phone or tablet | Mail and Wi-Fi settings |
| Saved password in Windows | Credential Manager on the calling computer |
| Mapped drive | `net use` on the calling computer |
| Forgotten remote desktop session | `quser /server:<name>` on servers the user works on |
| Scheduled task | Task Scheduler on the calling computer |
| Windows service | `Get-CimInstance Win32_Service | Where-Object StartName -like '*<username>*'` on the calling computer |

## Step 5: Unlock

```powershell
Unlock-ADAccount -Identity <username>
```

Only if the user forgot the password, or someone else may know it, set a new one. It asks you to type it, so it doesn't end up in the command history:

```powershell
$new = Read-Host -Prompt 'Temporary password' -AsSecureString
Set-ADAccountPassword -Identity <username> -Reset -NewPassword $new
Set-ADUser -Identity <username> -ChangePasswordAtLogon $true
```

Give it to the user in person or on the call you verified. `ChangePasswordAtLogon` doesn't work for accounts set to "password never expires", and some VPN and Wi-Fi sign-ins can't change a password.

## Linux Accounts

First find out where the account lives. If it is an Active Directory user, use the steps above. A server can also hold its own lock, on top of that one:

```bash
# Failed attempts that this server counted (RHEL 8, 9 and 10)
sudo faillock --user <username>

# Clear them for this one user
sudo faillock --user <username> --reset
```

Always give `--user`. Without it, `--reset` clears the records of **every** user, and those may be evidence. The older `pam_tally2` command isn't available in RHEL 8 and later.

## Verify

```powershell
Get-ADUser -Identity <username> -Properties LockedOut | Select-Object SamAccountName, LockedOut
```

- [ ] `LockedOut` is `False`
- [ ] The user signed in while you were still on the call
- [ ] It is still unlocked after 30 minutes
- [ ] The ticket shows how you checked the user, what locked the account and what you fixed

If it locks again, go back to step 3. Don't keep unlocking it.

## See also

- [Authentication Failures](../../../troubleshooting/authentication-failures/index.md)
- [Active Directory Common Issues](../../../../compute/windows-server/active-directory/troubleshooting/common-issues.md)
- [Security Runbooks](../index.md)
