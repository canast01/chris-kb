---
tags:
  - architecture
  - san
description: "Rules for running Cisco DCNM until you replace it, and for the MDS switches that it manages."
---
# Cisco DCNM — Standards

<div class="kb-summary">
Rules for DCNM until you replace it, and for the switches that it manages.

*Applies to: Cisco DCNM 11.5 (no longer supported) with MDS switches*
</div>

!!! danger "DCNM is no longer supported"
    Cisco ended support for DCNM 11.5 on **30 April 2026**. There are no more security fixes. Plan the move to [Nexus Dashboard](../../nexus-dashboard/index.md).

## Until You Replace It

| Rule | Why |
|---|---|
| Only reachable from the management network | It gets no security fixes any more |
| No new switches or features | You'd have to move them again soon |
| A backup each week, stored on another system | You need it for the move. See [Backup & Restore](../operations/backup-restore.md) |
| Save the switch settings separately | DCNM isn't a backup of the switches |
| Users come from a central login, one account per person | You can see who changed what |

**The switches don't need DCNM to work.** If it fails, servers still reach their storage. You then manage the switches on the command line.

## Rules for the Switches

| Rule | Value |
|---|---|
| Two separate fabrics | A and B, never connected with each other |
| VSANs | Different numbers in A and B, for example 10 and 20. Don't use VSAN 1 for data |
| Zones | One server port with the storage ports it needs |
| Zoning mode | Enhanced. Only one person can then change zones at a time |
| Default zone | Deny |
| Names | Device aliases, with the same pattern everywhere |

Check the default zone:

```text
show zone status vsan 10
```

It should say `default-zone: deny`. If it says `permit`, all devices without a zone can see each other.

!!! warning "Changing it can cut off servers"
    `no zone default-zone permit vsan 10` sets it to deny. First make sure that every device is in a zone. Change fabric A, check all servers, and only then change fabric B.

## See also

- [Cisco DCNM — How It Works](how-it-works.md)
- [Cisco MDS — Standards](../../mds/architecture/design-standards.md)
- [Nexus Dashboard](../../nexus-dashboard/index.md)
