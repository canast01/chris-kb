---
tags:
  - veeam
  - security
description: "Veeam roles in version 13: what each role may do, four-eyes authorization, rights on repositories, audit logs, syslog and a regular check."
---
# Veeam — Access Control

<div class="kb-summary">
Who may do what in Veeam, and how do you stop one person from deleting everything?

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "Backup Administrator\nwants to delete"
q: "Four-eyes:\nwaits"
b: "Second\nadministrator"
d: "Deleted"
n: "Nothing\nhappens"
a -> q
q -> b
b -> d: "approves"
b -> n: "refuses, or\n7 days pass"
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Backup Administrator
- **Changes:** who can see, restore and delete backups
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

## Roles

| Role | May do | Watch out |
|---|---|---|
| Backup Administrator | Everything | As few people as possible, but **at least two** |
| Security Administrator | Security checks, malware events, and approvals with four-eyes | |
| Backup Operator | Start and stop jobs, export and copy backups | **Can copy all data out** |
| Restore Operator | Restore, and **overwrite** machines and files | Can restore other people's data. Give it with care |
| Backup Viewer | Only look | |
| Tape Operator | Work with tapes, also **erase** them | |
| Incident API Operator | Report malware through the REST API | No console. MFA must be off for it |

There's no "Auditor" or "Read-Only" role. Use **Backup Viewer**. One person can have several roles. With *custom roles* you can limit someone to some machines and repositories.

Source: [Configuring roles](https://helpcenter.veeam.com/docs/vbr/userguide/configure_roles.html).

## Give Someone a Role

1. Main menu > **Users & Roles**
2. Click **Add**, enter the user, and choose the role
3. Ask the person to sign in and try it. Then test one thing that must **not** work

## Four-Eyes Authorization

With this, a second person must approve risky steps. Main menu > **Users & Roles** > **Authorization** > **Require additional approval for sensitive operations**.

| It covers | It doesn't help when |
|---|---|
| Deleting backups, repositories and storage | Someone controls the backup server itself |
| Changing users, MFA and automatic log-off | Someone deletes files directly on the storage |
| Making the lock time of a Linux repository shorter | Both people use the same account |

- You need at least two people with the role Backup Administrator or Security Administrator. Nobody can approve their own request
- A request that nobody answers is refused after 7 days. You can set 1 to 30 days
- While it's on, deleting with PowerShell, the REST API and Enterprise Manager doesn't work

**It doesn't replace an immutable copy.** Use both.

## Rights on Repositories

These are for backups that programs outside the backup server make, such as Veeam Agent on its own or database plug-ins.

- The **default** repository lets everyone store backups. Veeam does that for tests. **Change it**
- New repositories allow nobody

**Backup Infrastructure > Backup Repositories** > right-click > **Access permissions**.

## Who Did What?

| Where | What you see |
|---|---|
| **History** view | Jobs, restores and system tasks, with the user |
| Audit logs | Restores and file access. Windows: `%ProgramData%\Veeam\Backup\Audit` |
| Syslog | Events for your security team. Main menu > **Options** > **Event Forwarding** |

**Send events to another system.** An attacker on the backup server can delete local logs. Use TLS (port 6514).

## Check Every Three Months

1. Open **Users & Roles**, and compare the list with the people who still need it
2. Look for groups, and for accounts of people who left
3. Look at all restores of the last three months in **History**. Does each one have a reason?
4. Check the rights on the default repository
5. Write down the date and the result

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
