---
tags:
  - architecture
  - windows
  - active-directory
description: "How Active Directory works: sign-in with Kerberos, forests and domains, the five special roles, and how changes reach other servers."
---
# Active Directory — How It Works

<div class="kb-summary">
How Active Directory works: sign-in with Kerberos, forests and domains, the five special roles, and how changes reach other servers.

*Applies to: Windows Server 2019 / 2022 / 2025*
</div>

Active Directory (AD) knows all users, computers and groups. The servers that hold it are **domain controllers (DCs)**. This is what happens when someone signs in and opens a shared folder:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
u: "User signs in"
t: "DC checks the password\nand gives a main ticket"
s: "User opens a folder:\nthe DC gives a ticket\nfor that server"
f: "The file server checks\nthe ticket and the rights"
u -> t
t -> s
s -> f
```

This is **Kerberos**. The password itself never goes over the network, and the file server doesn't have to ask the DC.

- **The clocks must match.** By default, more than **5 minutes** of difference breaks the sign-in.
- **DNS must work.** Computers find a DC through DNS. Most "AD is broken" cases are DNS or time.
- A main ticket is valid for 10 hours. **Someone who is new in a group must sign out and in again**, because the groups are in the ticket.
- Since July 2026, DCs with current updates no longer give out old **RC4** tickets by default. Very old systems can then fail. See [RC4](../security/encryption.md#kerberos-and-rc4).

If Kerberos isn't possible, for example when someone uses an IP address instead of a name, Windows may fall back to **NTLM**. It's older and weaker.

## Forest, Domain, OU

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
f: "Forest: the real\nsecurity border"
a: "Domain: users,\ncomputers, rules"
b: "Another domain,\nonly if needed"
o: "OU: a folder for\nrules and rights"
f -> a
f -> b
a -> o
```

| Part | What it is |
|---|---|
| Forest | Everything together. Admins of one domain can get control of the whole forest. **So a second domain doesn't keep anyone out** |
| Domain | Users and computers with common rules. One domain is enough for most companies |
| OU | A folder in a domain. Group Policy and rights are set on it |
| Site | A place with a fast network. Computers then use a DC nearby |
| Global catalog | A short list of all objects in the forest. **Turn it on for every DC** |
| SYSVOL | A shared folder on each DC with the files of Group Policy |

## The Five Special Roles

Almost every change can be made on any DC. Only these five jobs belong to **one** DC at a time. They are called FSMO roles:

| Role | One per | What fails without it |
|---|---|---|
| PDC emulator | Domain | **You notice this one first:** time, new passwords, account lockouts |
| RID master | Domain | After a while, no new users, groups or computers |
| Infrastructure master | Domain | Nothing, if every DC is a global catalog, or if the AD Recycle Bin is on |
| Schema master | Forest | Only updates of the schema, such as for a new Windows version |
| Domain naming master | Forest | Only adding and removing domains |

See who has them:

```powershell
netdom query fsmo
```

- **The old DC still works?** *Transfer* the role.
- **It's gone for good?** *Seize* the role on another DC. **Never connect the old one again.** Install it new, and remove what's left of it from AD.

Source: [FSMO roles](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-fsmo-roles).

## How Changes Reach Other DCs

| Where | How fast, by default |
|---|---|
| In the same site | The first DC hears about it after 15 seconds |
| To another site | Every **180 minutes**. The shortest setting is 15 |

So a new user at head office may be missing in a branch for up to 3 hours. That isn't a fault. For faster copies, change the site link. Source: [the interval](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/determining-the-interval).

**New passwords are quicker:** the PDC emulator hears about them at once. When another DC doesn't accept a password, it asks there first.

Check it:

```powershell
repadmin /replsummary
repadmin /showrepl
```

There should be no failures. **A DC that was away for too long (180 days in most forests) must not come back.** It could bring back deleted objects. Install it new.

## What's on the Disk

| Path | What it holds |
|---|---|
| `C:\Windows\NTDS\ntds.dit` | The database, with the password hashes of **everyone** |
| `C:\Windows\NTDS\*.log` | Its logs |
| `C:\Windows\SYSVOL` | Group Policy files and scripts |

!!! danger "Protect every copy of a DC"
    Whoever has a backup, a snapshot or the disk of a DC has all accounts. Protect it like the DC itself.

## How Many DCs

- **At least two in each domain.** With one, a broken server stops everything.
- Back up **at least two DCs of each domain**, with the *system state* ([Microsoft](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-determine-how-to-recover)).
- **Two DCs aren't a backup.** What's deleted on one is soon deleted on the other.
- Don't put other programs on a DC.

See [backup and restore](../operations/backup-restore.md).

## See also

- [Ports](ports.md)
- [Design Standards](design-standards.md)
- [Authentication](../security/authentication.md)
- [Common Issues](../troubleshooting/common-issues.md)
