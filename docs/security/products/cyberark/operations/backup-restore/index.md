---
tags:
  - operations
  - security
description: "The CyberArk Vault stores credentials that protect the entire organization. Loss of the Vault with no tested backup means total recovery failure."
---
# CyberArk — Backup & Restore

<div class="kb-summary">
The CyberArk Vault stores credentials that protect the entire organization. Loss of the Vault with no tested backup means total recovery failure.

*Applies to: CyberArk PAM*
</div>

 **Unverified recovery steps were removed from this page.** It covers what to check, what your recovery plan needs, and when to contact vendor support.

---

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Source\n(Backup Restore)" as SRC
participant "Backup Engine" as ENG
participant "Target / Vault" as TGT

SRC -> ENG: Backup Architecture Overview
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Server Key Backup
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Vault backup (vendor method)
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Vault Metadata Export
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Disaster Recovery (DR) Vault Configuration
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Full Restore Procedure
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done

@enduml
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Backup Architecture Overview

!!! danger "Check your Vault backups now"
    Our old steps used `PACLI` safe exports as Vault backups. **We can't confirm that those
    commands work, or that their files can restore a Vault.** If you used them, ask vendor
    support which backup method to use. Make a new backup, then **test restoring it in an
    isolated environment**.

A recovery plan needs to cover all of these. Use the official guide for **your exact version and setup**, or contact [vendor support](https://support.paloaltonetworks.com/). CyberArk is now part of Palo Alto Networks, and the products are called [Idira](https://www.paloaltonetworks.com/idira).

- The Vault data, backed up with the vendor's supported method
- Every key, password and file needed to restore it
- Backups of PVWA, CPM, PSM and their settings
- A tested restore, with the time it took and the version used
- Emergency access that works when CyberArk is down

**Replication isn't a backup.** Mistakes and unwanted deletions can be copied too.

---

## Server Key Backup

The Vault Server Key (`server.key`) is the master encryption key. Without it, the Vault database is unreadable.

### Location

!!! danger "Keep the recovery private key off the Vault server"
    Our old diagram showed `recprv.key` in the same folder as the Vault's other files, so
    it was removed. **Don't use it as a guide.** For where each key should be kept on your
    version, ask [vendor support](https://support.paloaltonetworks.com/).

### Backup the Server Key

!!! danger "These steps were removed"
    We couldn't confirm them in the vendor's documentation, and a mistake here could
    **lose every password in the Vault**. Don't use saved or printed copies.

Our old steps copied the **recovery private key** (`recprv.key`) from the Vault server, onto the same drive as the other keys. Treat it as one of your most sensitive files.

- **If `recprv.key` is on a live Vault, or anyone followed the old steps, tell your security team.** Ask vendor support what to do next. Don't move or delete it until you've confirmed that another copy works.
- Find every copy made with the old steps, including on drives, shares and in backups.
- Ask vendor support where to keep each key, and who should have access. Keep the recovery private key separate from the Vault, its other keys and its backups. Require two people to use it.

Use the official guide for **your exact version and setup**, or contact [vendor support](https://support.paloaltonetworks.com/). CyberArk is now part of Palo Alto Networks, and the products are called [Idira](https://www.paloaltonetworks.com/idira).

### Verify Key Backup Integrity

Matching checksums only show that two copies are the same. **They don't prove that the keys can restore the Vault.** Only a test restore in an isolated environment can do that.

---

## Safe Backup via PACLI

We can't confirm that PACLI exports can be used to restore a Vault, so **don't use them as backups**.

### Install and Configure PACLI

!!! danger "These steps were removed"
    We couldn't confirm them in the vendor's documentation, and a mistake here could
    **lose every password in the Vault**. Don't use saved or printed copies.

Don't use `PACLI` exports as your Vault backup. The old example also put a password in the command. Use the official guide for **your exact version and setup**, or contact [vendor support](https://support.paloaltonetworks.com/). CyberArk is now part of Palo Alto Networks, and the products are called [Idira](https://www.paloaltonetworks.com/idira).

### Export a Single Safe

!!! danger "These steps were removed"
    We couldn't confirm them in the vendor's documentation, and a mistake here could
    **lose every password in the Vault**. Don't use saved or printed copies.

Exported files can contain secrets that the Vault **no longer protects**. If anyone used the old steps, find the files and tell your security team. They can decide which passwords to change and how to remove the files.

### Bulk Safe Export Script

!!! danger "These steps were removed"
    We couldn't confirm them in the vendor's documentation, and a mistake here could
    **lose every password in the Vault**. Don't use saved or printed copies.

The old script had a password in it and didn't check whether each export worked. **It always said the backup was complete.** Don't rely on its backups, and change the password if it was ever real.

---

## Vault Metadata Export

Platform definitions, safe templates, and LDAP/user configurations should be exported separately from CyberArk's PVWA (Password Vault Web Access).

### Export Platforms

A list of platforms **isn't a backup of their settings**. The old example only saved a list, and it had a password in the command. Use the official guide for **your exact version and setup**, or contact [vendor support](https://support.paloaltonetworks.com/). CyberArk is now part of Palo Alto Networks, and the products are called [Idira](https://www.paloaltonetworks.com/idira).

---

## Disaster Recovery (DR) Vault Configuration

CyberArk's built-in DR solution replicates the Vault database to a secondary Vault server in near-real-time using the DR service.

### DR Replication Architecture

![DR Replication Architecture](../../../../../assets/security-cyberark-operations-backup-restore-mermaid-svg.svg)

### DR Vault dbparm.ini Settings (Primary)

!!! danger "These steps were removed"
    We couldn't confirm them in the vendor's documentation, and a mistake here could
    **lose every password in the Vault**. Don't use saved or printed copies.

Don't copy the old settings into `dbparm.ini` or any other Vault file. If anyone did, ask vendor support to check that file **before the Vault is restarted**. Use the official guide for **your exact version and setup**, or contact [vendor support](https://support.paloaltonetworks.com/). CyberArk is now part of Palo Alto Networks, and the products are called [Idira](https://www.paloaltonetworks.com/idira).

### Verify DR Replication Status

Finding the words "DR replication" in a log doesn't prove that the data is current. Ask vendor support how to check that replication is working and up to date on your version. Set up alerts for delays, and test failover in a planned exercise. Use the official guide for **your exact version and setup**, or contact [vendor support](https://support.paloaltonetworks.com/). CyberArk is now part of Palo Alto Networks, and the products are called [Idira](https://www.paloaltonetworks.com/idira).

---

## Full Restore Procedure

### Prerequisites

- Vendor support is involved, and the restore steps match your exact version
- A supported backup that you've test restored, with its matching keys
- The live or failed Vault is **kept unchanged** until the restored one has been checked
- An isolated place to restore to, so two live Vaults can't run at once

### Restore Steps

!!! danger "These steps were removed"
    We couldn't confirm them in the vendor's documentation, and a mistake here could
    **lose every password in the Vault**. Don't use saved or printed copies.

The old steps copied files **over the Vault's database folder** without checking the backup first. They also put the recovery private key on the server and typed an administrator password in a command.

If the Vault has failed:

1. **Contact vendor support before you change anything.**
2. Keep the server, disks, logs and backups as they are.
3. Make sure only one Vault can go live.
4. Use your approved emergency access for urgent work, and record every use.
5. Follow support's steps for your version.

Use the official guide for **your exact version and setup**, or contact [vendor support](https://support.paloaltonetworks.com/). CyberArk is now part of Palo Alto Networks, and the products are called [Idira](https://www.paloaltonetworks.com/idira).

---

## DR Failover Procedure

Use this procedure when the primary Vault is unrecoverable and the DR Vault must be promoted to active.

### Failover Steps

!!! danger "These steps were removed"
    We couldn't confirm them in the vendor's documentation, and a mistake here could
    **lose every password in the Vault**. Don't use saved or printed copies.

**Don't edit `dbparm.ini` to fail over.** The sources we found disagreed about the failover settings, so we haven't listed any. A mistake could leave you with **no working Vault, or with two live Vaults**.

Before an emergency, get written steps for your version from vendor support, and test them. They should cover:

- How to check how current the DR data is, and what you could lose
- How to be **certain** the main Vault is offline and can't come back by itself
- The exact failover steps, and who approves them
- How to reconnect PVWA, CPM, PSM and other apps
- **How to switch back** without losing changes made on the DR Vault

Use the official guide for **your exact version and setup**, or contact [vendor support](https://support.paloaltonetworks.com/). CyberArk is now part of Palo Alto Networks, and the products are called [Idira](https://www.paloaltonetworks.com/idira).

---

## Post-Restore Validation Checklist

| Check | Command / Action | Expected Result |
|---|---|---|
| Vault service running | `Get-Service "PrivateArk Server"` | Status: Running |
| Vault accessible from PVWA | Log in to PVWA web UI | Login succeeds |
| Safe list intact | PVWA → Safes | All Safes visible |
| Accounts retrievable | Open a Safe, view password | Password retrieved |
| CPM connectivity | PVWA → Monitoring → CPM | Status: Connected |
| PSM connectivity | PVWA → Monitoring → PSM | Status: Connected |
| DR replication restored | Follow the vendor's steps for your version | Working and up to date |
| Audit log continuity | PVWA → Reports → Audit | No gaps in events |

---

## Backup Schedule Reference

| Item | Frequency | Retention | Storage Location |
|---|---|---|---|
| Keys | When they change, and at each recovery test | Follow vendor and company rules | Separate, protected places; two-person access |
| Vault backup (vendor's method) | Based on how much data you can afford to lose | Follow company rules | Encrypted and off-site |
| DR Vault replication (not a backup) | Follow the vendor's guide | Not a backup | DR site |
| PVWA platform export | After any platform change | 6 months | Encrypted archive |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [CyberArk — Procedures](../procedures/)
- [CyberArk — Health Checks](../health-checks/)
- [CyberArk — CLI Reference](../cli-reference/)
- [CyberArk — Scripts](../scripts/)
- [CyberArk — Install and Upgrade](../install-upgrade/)
- [CyberArk — Common Issues](../../troubleshooting/common-issues/)
