---
tags:
  - netapp
  - security
description: "Who may do what in ONTAP: cluster roles, SVM roles, your own roles for tools, accounts, the audit log and file auditing."
---
# ONTAP — Access Control

<div class="kb-summary">
Who may do what in ONTAP: ready-made roles, your own roles, and who did what.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Account"
c: "Cluster role\nsees everything"
s: "SVM role\nsees one SVM"
a -> c: "admin team"
a -> s: "app team"
```
## Before you begin

- **Access:** the `admin` role on the cluster
- **Way back:** keep one session open, and test every change in a **second** one. You can lock yourself out
- **Test:** try it on one test system first, and get approval for the real one

## Ready-Made Roles for the Cluster

| Role | May do |
|---|---|
| `admin` | everything |
| `admin-no-fsa` | nearly everything, but can't see file names through File System Analytics |
| `readonly` | look at everything, except security settings |
| `backup` | NDMP backup. Can look at volumes |
| `snaplock` | create, change and move volumes for SnapLock |
| `none` | nothing |

`autosupport` belongs to ONTAP itself. You can't give it to anybody.

## Ready-Made Roles for One SVM

| Role | May do |
|---|---|
| `vsadmin` | everything in this SVM, except moving volumes |
| `vsadmin-volume` | volumes, LUNs, snapshots and protocols |
| `vsadmin-protocol` | protocols and LUNs |
| `vsadmin-backup` | NDMP, snapshots and SnapMirror |
| `vsadmin-snaplock` | volumes and SnapLock, **also deleting protected files** (privileged delete) |
| `vsadmin-readonly` | only look |

Sources: [cluster roles](https://docs.netapp.com/us-en/ontap/authentication/predefined-roles-cluster-administrators-concept.html), [SVM roles](https://docs.netapp.com/us-en/ontap/authentication/predefined-roles-svm-administrators-concept.html).

## Your Own Role

For each tool, make a role that can do **only** what the tool needs. Start with nothing, then add:

```bash
security login role create -role monitor-role -cmddirname "DEFAULT" -access none
security login role create -role monitor-role -cmddirname "version" -access readonly
security login role create -role monitor-role -cmddirname "volume show" -access readonly
security login role create -role monitor-role -cmddirname "snapmirror show" -access readonly
security login create -user-or-group-name svc-monitor -application ssh -authentication-method publickey -role monitor-role
# Check
security login role show -role monitor-role
```

- The more exact line wins: `volume` with `all` and `volume snapshot` with `readonly` means snapshots can only be looked at
- `already exists`? **Don't delete it.** Find out what uses it, or choose another name
- For tools that use the REST API, there are [separate roles](https://docs.netapp.com/us-en/ontap-cli/security-login-rest-role-show.html)

More about keys and sign-in: [Authentication](authentication.md).

## Who Has Access Now?

```bash
security login show
security login show -role admin
```

Go through the list twice a year. For each line: who is it, and do they still need it?

**Somebody leaves?** First check that no script uses the account. Lock it, wait some weeks, and only then delete it. Never lock the last account with the `admin` role.

??? danger "Did you use the old account commands from this page?"

    They made an admin account, changed passwords, and locked or **deleted** accounts.

    - Keep every open admin session open
    - Test the sign-in from a second one
    - Look for admin accounts that nobody knows
    - Locked out? Don't restart anything. Call NetApp Support

## Audit Logging

ONTAP writes down who changed what. **Commands that only show something aren't logged**, unless you switch that on.

```bash
security audit log show
security audit log show -username admin
# What is logged?
security audit show
```

- Somebody with all rights could try to hide something. So send the log to another server: [Logs to another system](hardening.md#logs-to-another-system)
- Once a day, ONTAP checks whether the log files were changed, and sends an alert

More: [How ONTAP logs](https://docs.netapp.com/us-en/ontap/system-admin/ontap-implements-audit-logging-concept.html).

## Who Opened Which File?

That's a **different** log, for NFS and SMB files. It needs its own volume, and costs some speed:

```bash
vserver audit create -vserver svm1 -destination /audit_logs -events file-ops,cifs-logon-logoff
vserver audit enable -vserver svm1
vserver audit show -vserver svm1
```

!!! warning "Watch the space of the log volume"
    If ONTAP can't write the log any more, **users may not be able to work with their files**. Set an alarm for this volume.

It only logs files and folders where you have set audit rules. Guide: [File auditing](https://docs.netapp.com/us-en/ontap/nas-audit/index.html).

**FPolicy** goes further: another product decides whether a file may be opened. Look with `fpolicy show`.

## Verify

- The new account can do its job, **and nothing else**. Test something that must fail
- You can still sign in as administrator, in a new session

## See also

- [ONTAP — Authentication](authentication.md)
- [ONTAP — Hardening](hardening.md)
- [ONTAP — Encryption](encryption.md)
