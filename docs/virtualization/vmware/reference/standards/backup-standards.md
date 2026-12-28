---
tags:
  - reference
  - vmware
description: "Example backup standard: how often, how long, where copies are kept, restore tests and vCenter backup."
---
# Backup Standards

<div class="kb-summary">
What gets a backup, how long you keep it, and how you know that it works.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

!!! note "This is an example to adapt"
    Names, numbers and times here are **a starting point, not rules from Broadcom**. Change them to fit your organization, and write down who approved them. Facts from Broadcom have a link.

```d2
direction: right

a: "VM"
b: "Backup"
c: "Second copy,\nother place"
d: "Copy that nobody\ncan change or delete"
e: "Restore test"

a -> b -> c -> d
b -> e
```

## How often and how long

Ask the owner two questions: **how much work can you lose**, and **how long can you be down?** Then choose:

| Level | Backup | Keep | Test a restore |
|---|---|---|---|
| **Gold** | Daily or more often | 30 days | Every 3 months |
| **Silver** | Daily | 14 days | Once a year |
| **Bronze** | Weekly | 4 weeks | Once a year |
| **None** | No backup. The owner agrees **in writing** | | |

Laws or contracts may ask for longer.

## Rules

- **Keep one copy that can't be changed or deleted**, even by an admin. Attackers delete backups first
- Keep one copy in **another place**
- Don't keep the only backup on the same storage as the VM
- Use app-aware backup for databases and domain controllers
- A backup counts only after **a restore has worked**
- A snapshot isn't a backup

## vCenter

- Daily **file-based** backup, from port 5480
- Keep it **outside** the cluster that vCenter runs on
- Keep the encryption password in the vault. **Without it, you can't restore**
- Take one before every upgrade

Steps: [vCenter backup](../../operations/runbooks/vcenter-backup.md). Also back up NSX, SDDC Manager and the distributed switch settings, if you have them.

## Check every day

- Failed jobs, **and VMs that aren't in any job**
- Snapshots that the backup tool left behind
- A failed job for a gold VM: solve it the same day

Steps: [Backup failure](../../operations/runbooks/backup-failure.md).

## See also

- [Tagging standards](tagging-standards.md)
- [Snapshot standards](snapshot-standards.md)
