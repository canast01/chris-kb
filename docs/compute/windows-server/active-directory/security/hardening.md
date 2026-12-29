---
tags:
  - windows
  - security
description: "Harden Active Directory domain controllers: security baseline, services, auditing, alerts, attack paths and krbtgt."
---
# Active Directory — Hardening

<div class="kb-summary">
Protect the domain controllers, record what matters, and close the paths attackers use most.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
a: "Protect the DCs"
b: "Remove risky settings"
c: "Turn on auditing"
d: "Send the logs away"
e: "Alert and practice"
a -> b
b -> c
c -> d
d -> e
```

DC means domain controller.

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** Domain Admin
- **Changes:** test each policy on one DC, or in a test domain. Change one thing at a time, so that you know what broke
- **Names:** replace anything in `<angle brackets>` with your own value

## Protect the DCs

- Run **only** AD and DNS on them. No other apps, no web browsing
- Install Windows updates every month
- Allow remote access only from admin workstations
- Treat the virtual hosts, storage and backups of a DC like the DC itself
- Use Server Core if your tools allow it

## Use Microsoft's Security Baseline

1. Get the [Security Compliance Toolkit](https://www.microsoft.com/download/details.aspx?id=55319), and pick the baseline for your Windows version
2. Compare it with your settings in **Policy Analyzer**
3. Import the **Domain Controller** policy as a new policy, and test it
4. Link it to the built-in **Domain Controllers** OU, directly under the domain:

    ```powershell
    New-GPLink -Name "<baseline_policy>" -Target "OU=Domain Controllers,<domain_DN>"
    ```

DCs must stay in that OU. A policy linked anywhere else won't reach them.

## Turn Off What You Don't Need

The Print Spooler on a DC can help an attacker:

```powershell
Invoke-Command -ComputerName <dc> { Get-Service Spooler | Select-Object Status, StartType }
Invoke-Command -ComputerName <dc> { Stop-Service Spooler; Set-Service Spooler -StartupType Disabled }
```

Then stop normal users from adding computers to the domain. The default lets each user add 10:

```powershell
Get-ADObject (Get-ADDomain).DistinguishedName -Properties 'ms-DS-MachineAccountQuota'
Set-ADDomain -Identity <domain> -Replace @{'ms-DS-MachineAccountQuota' = 0}
```

First make sure that the people who join computers have the right [delegated to them](access-control.md#give-a-team-only-what-it-needs).

## Close Common Attack Paths

| Attack | What helps |
|---|---|
| Guessing service passwords offline | [gMSAs](authentication.md#service-accounts), long passwords and no RC4 |
| Accounts without pre-authentication | Untick **Do not require Kerberos preauthentication** |
| Copying all passwords by pretending to be a DC | Check who has the replication rights |
| Weak certificate templates | Review AD CS. Don't let normal users choose the name in a certificate |
| Forged Kerberos tickets | [Change the krbtgt password](../operations/procedures.md#change-the-krbtgt-password) |

See who can copy the passwords:

```powershell
Import-Module ActiveDirectory
$dn = (Get-ADDomain).DistinguishedName
$rights = '1131f6aa-9c07-11d1-f79f-00c04fc2dcd2', '1131f6ad-9c07-11d1-f79f-00c04fc2dcd2'
(Get-Acl "AD:\$dn").Access |
  Where-Object { $_.ObjectType -in $rights -and $_.AccessControlType -eq 'Allow' } |
  Select-Object IdentityReference, ObjectType
```

Expect the DC groups, `Administrators` and maybe your Entra Connect account. Accounts with **full control** of the domain can do it too, and this list doesn't show them.

## Turn On Auditing

In a policy for the Domain Controllers OU, open **Advanced Audit Policy Configuration** and record at least:

- Account Management: users, computers and groups (success)
- Account Logon: both Kerberos types (success and failure)
- DS Access: Directory Service Changes (success)
- Logon/Logoff: Logon, Special Logon and Account Lockout
- Policy Change: Audit Policy Change (success)

Check it on a DC with `auditpol /get /category:*`. Make the Security log large enough, and send it to your SIEM.

## Alert on These Events

| Event | What happened |
|---|---|
| 4728, 4732, 4756 | Someone was added to a group. Alert for admin groups |
| 4720, 4726 | An account was created or deleted |
| 4724 | Someone reset another person's password |
| 4740 | An account was locked |
| 5136 | An AD object changed. Alert for Group Policy and `AdminSDHolder` |
| 1102 | **The Security log was cleared** |

## Defender for Identity

It watches DCs for attacks such as stolen tickets, and needs a license such as Microsoft 365 E5.

- **Windows Server 2019 or later:** use sensor version 3. Turn it on in the Defender portal, on DCs that already have Defender for Endpoint, or use the onboarding package
- **Windows Server 2016:** install sensor version 2

Cover **every** DC. See [the current requirements](https://learn.microsoft.com/en-us/defender-for-identity/deploy/deploy-defender-identity).

## Verify

- The Print Spooler is off on every DC
- A test user added to a test admin group raises an alert
- `gpresult /h <file>.html` on a DC shows the baseline policy
- You practiced a [forest recovery](../operations/backup-restore.md#if-every-dc-is-lost-or-attacked) in the last year

## See also

- [Active Directory — Access control](access-control.md)
- [Active Directory — Encryption](encryption.md)
- [Securing Active Directory (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/best-practices-for-securing-active-directory)
