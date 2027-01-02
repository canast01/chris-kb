---
tags:
  - netapp
  - security
search:
  boost: 1.5
description: "Secure an ONTAP cluster: the most useful steps first, what to check, and the command for each step."
---
# ONTAP — Hardening

<div class="kb-summary">
The most useful steps first, what ONTAP already does by itself, and how to check it.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Sign-in:\nown accounts, two factors"
b: "2. Snapshots that\nnobody can delete"
c: "3. Two people approve\ndangerous commands"
e: "4. Old protocols off"
f: "5. Logs go to\nanother system"
a -> b -> c -> e -> f
```

## Before you begin

- **Access:** the `admin` role on the cluster
- **Way back:** keep one admin session open, and test every change from a **second** window. Make sure you can reach the Service Processor too
- **Test:** try it on a test system first, and get approval for the real one

## Checklist

- [ ] Every admin has an own account, with [two factors](authentication.md#two-factors-for-ssh)
- [ ] `diag` is locked, and sessions end after 10 minutes
- [ ] Important volumes have [locked snapshots](#snapshots-that-nobody-can-delete)
- [ ] Two people approve deleting volumes and snapshots
- [ ] SMB 1, Telnet, RSH and SNMP v1/v2c are off
- [ ] The audit log goes to another system
- [ ] [Data is encrypted](encryption.md), and the keys are saved outside the cluster
- [ ] Management has its own network, and only admin computers reach it

## Accounts

```bash
# Who can sign in, and how?
security login show
# Lock the account for support work. Support asks you to unlock it
security login lock -username diag -vserver <cluster-name>
# End a session after 10 minutes. 0 means never
system timeout modify -timeout 10
```

Scripts and monitoring get [their own role](access-control.md) with few rights, never `admin`. For SnapCenter or Veeam, use the list of rights in the guide of that product.

### Account Lockout Policy

ONTAP locks a **local** account after 5 wrong passwords in a row, unless someone changed that. The setting belongs to the role:

```bash
security login role config show -role admin -fields max-failed-login-attempts,lockout-duration
```

NetApp lists `lockout-duration` as outdated. With the value `0`, the lock lasts **1 hour**.

**Keep a second admin account,** because someone could lock the first one on purpose.

## Snapshots That Nobody Can Delete

This is the best protection against ransomware: until the time is over, **nobody** can delete a locked snapshot. Not even you.

You need the SnapLock license (part of ONTAP One) and a started compliance clock.

```bash
snaplock compliance-clock show
volume modify -vserver <svm> -volume <volume> -snapshot-locking-enabled true
# Keep one snapshot per day, locked for 7 days
volume snapshot policy create -vserver <svm> -policy locked-7d -enabled true -schedule1 daily -count1 8 -retention-period1 "7 days"
volume modify -vserver <svm> -volume <volume> -snapshot-policy locked-7d
```

!!! warning "Start small"
    Locked snapshots use space that you **can't** free early, and the volume can't be deleted either. Begin with a few days. You also can't go back to an ONTAP version before 9.12.1 while they exist.

Source: [Lock a snapshot](https://docs.netapp.com/us-en/ontap/snaplock/snapshot-lock-concept.html).

## Two People for Dangerous Commands

With **multi-admin verification**, one admin asks and another one approves.

```bash
# Example: 3 people, and 1 of the others must approve
security multi-admin-verify approval-group create -name storage-admins -approvers anna,ben,cara
security multi-admin-verify modify -approval-groups storage-admins -required-approvers 1 -enabled true
security multi-admin-verify rule create -operation "volume delete"
security multi-admin-verify rule create -operation "volume snapshot delete"
```

- You need **more** approvers than the number that must approve
- Turning it off needs approval too. If all approvers are gone, only NetApp Support can help
- Scripts that delete volumes will stop and wait

Source: [Multi-admin verification](https://docs.netapp.com/us-en/ontap/multi-admin-verify/index.html).

## Old Protocols

**TLS:** new versions of ONTAP only allow TLS 1.2 and 1.3. Just check it, because old clusters can keep old settings:

```bash
security config show
# Only if an older version is listed
set -privilege advanced
security config modify -supported-protocols TLSv1.3,TLSv1.2
set -privilege admin
```

**Telnet and RSH** are off by default. Check with `security protocol show`.

**SMB 1:** look for old clients first. They lose access.

```bash
vserver cifs session show -fields protocol-version,address
vserver cifs options modify -vserver <svm> -smb1-enabled false
# Signing protects against changes on the way
vserver cifs security modify -vserver <svm> -is-signing-required true
```

**SSH:** look at the list with `security ssh show`. `security ssh modify` **replaces** the whole list. So check that your admin tools support what you leave in.

## SNMP

Use version 3 only. Version 1 and 2c send the password as plain text.

```bash
# ONTAP asks for the protocols and passwords. Choose sha2-256 and aes128
security login create -user-or-group-name snmpv3monitor -application snmp -authentication-method usm
# Does the monitoring work with the new user? Then remove the old names
system snmp community show
system snmp community delete -community-name <name>
```

## Logs to Another System

An attacker on the cluster can't delete logs that are somewhere else.

```bash
# 1. What admins did. This is the most important one
cluster log-forwarding create -destination <log-server> -port 6514 -protocol tcp-encrypted
cluster log-forwarding show
# 2. Problems and warnings
event notification destination create -name siem -syslog <log-server>
event notification create -filter-name important-events -destinations siem
```

Changes are always logged. Reading (`show`) is not, unless you turn it on ([NetApp](https://docs.netapp.com/us-en/ontap/system-admin/ontap-implements-audit-logging-concept.html)). Look at the log on the cluster with `security audit log show`.

**Who opened which file?** That's a separate log, for each SVM. Turn it on only if you need it, because it writes a lot:

```bash
# The path must exist. Use a volume of its own
vserver audit create -vserver <svm> -destination /audit_logs -events file-ops,cifs-logon-logoff -rotate-size 100MB -rotate-limit 50
vserver audit enable -vserver <svm>
```

## AutoSupport

It tells NetApp about failures, so leave it on. Send it with HTTPS:

```bash
system node autosupport modify -node * -transport https
system node autosupport check show
```

## For Auditors

| Question | Command |
|---|---|
| Is the data encrypted? | `volume show -fields is-encrypted` |
| Which TLS versions? | `security config show` |
| Who has which rights? | `security login show` and `security login role show` |
| Is there single sign-on? | `security saml-sp show` |
| Where do logs go? | `cluster log-forwarding show` |
| Where are the keys? | `security key-manager keystore show` |

## Verify

- [ ] You can sign in from a **new** window, and the monitoring still works
- [ ] A test entry arrives on the log server
- [ ] Deleting a test volume asks for approval
- [ ] A locked test snapshot can't be deleted

## See also

- [ONTAP — Authentication](authentication.md)
- [ONTAP — Encryption](encryption.md)
- [ONTAP — Access Control](access-control.md)
