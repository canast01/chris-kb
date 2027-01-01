---
tags:
  - architecture
  - windows-server
description: "Windows Server standards: names, disks, Group Policy, remote management, logs, updates and a hand-over list."
---
# Windows Server — Standards

<div class="kb-summary">
What every Windows server should have in common, and why. The steps are on the linked pages.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24

l: "1. Local policy"
s: "2. Site"
d: "3. Domain"
o: "4. Parent OU"
c: "5. The server's own OU"
r: "The last one wins"
l -> s -> d -> o -> c -> r
```

This is the order of Group Policy. An **Enforced** policy is the exception: nothing below can change it.

!!! note "These are suggestions"
    Your company's rules come first. Write down each exception, with an owner and an end date.

## The Standard

| Area | Standard | Steps |
|---|---|---|
| Version | Windows Server 2025, if the application supports it | [Plan](../../deploy/index.md#plan) |
| Name | Up to 15 characters: letters, digits and `-` | [Set the name](../../deploy/index.md#set-the-name-and-network) |
| Disks | Data on its own drive, not on `C:` | [Add a data disk](../../operations/procedures/index.md#add-a-data-disk) |
| Time | From the domain. Don't set your own time servers on members | [Time](#time) |
| Security settings | The Microsoft baseline, through Group Policy | [Use the baseline](../../security/hardening/index.md#use-the-microsoft-baseline) |
| Local administrator | A different password on every server, with Windows LAPS | [Passwords](../../security/access-control/index.md#local-administrator-passwords) |
| Service accounts | Group managed accounts (gMSA) where possible | [Service accounts](../../security/authentication/index.md#service-accounts) |
| Antivirus | On and up to date | [Antivirus](../../security/hardening/index.md#antivirus) |
| Updates | Every month, first on test servers | [Monthly updates](../../operations/install-upgrade/index.md#install-monthly-updates) |
| Logs | A copy goes to a central system | [Useful logs](../../security/hardening/index.md#keep-useful-logs) |

## Group Policy

- Put servers in their own OU, with one OU below it for each role
- Make small policies with clear names, such as `Servers - Security baseline`
- Don't change the *Default Domain Policy* for anything but password, lockout and Kerberos rules
- Use **Enforced** and **Block Inheritance** rarely. They make faults hard to find

See what a server really gets:

```powershell
gpresult /scope computer /h C:\Temp\gp.html
```

## Remote Management

- WinRM is already on. In a domain, it signs in with Kerberos, and the content is encrypted, also on port 5985
- Limit the port to your management network
- **Leave `TrustedHosts` empty in a domain.** You only need it without Kerberos, and it switches off the check of who the server is
- Outside a domain, use [HTTPS](../../../../automation/powershell/operations/procedures/index.md#remoting-over-https)

## Time

```cmd
w32tm /query /source
w32tm /query /status
```

A domain member must show a domain controller. `Local CMOS Clock` means that it isn't synchronized. Kerberos logins fail when clocks differ by more than 5 minutes.

Only the domain controller with the role *PDC emulator* takes its time from outside.

## Audit Policy

Microsoft has a [table of recommended settings](https://learn.microsoft.com/windows-server/identity/ad-ds/plan/security-best-practices/audit-policy-recommendations). The baseline already sets most of them.

- Use the **advanced** audit policy, with its subcategories. Don't mix it with the nine old categories
- Don't turn on everything. File access and privilege use can fill the log so fast that you lose what matters

```powershell
auditpol /get /category:*
Get-WinEvent -ListLog Security |
    Select-Object LogName, LogMode, @{N='MaxMB'; E={$_.MaximumSizeInBytes / 1MB}}
```

Choose the size so that the log holds at least a few days. How big that is depends on the server: look at the oldest event.

## Updates

| Group | When | Restart |
|---|---|---|
| Test | In the days after Microsoft's update day (second Tuesday) | Automatic |
| Production | About one week later, if the test group is fine | In the maintenance window |
| Urgent | A fault that attackers already use: as soon as possible | Agreed with the owner |

WSUS still works, but gets no new features. For new setups, look at Azure Update Manager. See [On its way out](../../operations/common-issues/index.md#on-its-way-out).

## Before It Goes Live

- [ ] The name follows the rules, and DNS works in both directions
- [ ] It's in the right OU, and `gpresult` shows the expected policies
- [ ] `w32tm /query /source` shows a domain controller
- [ ] All updates are installed, and no restart is waiting
- [ ] LAPS has saved a password for this server
- [ ] The antivirus is on, with new signatures
- [ ] The firewall is on for all three profiles
- [ ] Events arrive in the central log system
- [ ] Monitoring shows the server, and a test alert reached a person
- [ ] A backup ran, **and a restore was tested**
- [ ] The owner is written down

## See also

- [Deploy](../../deploy/index.md)
- [Hardening](../../security/hardening/index.md)
- [Health checks](../../operations/health-checks/index.md)
