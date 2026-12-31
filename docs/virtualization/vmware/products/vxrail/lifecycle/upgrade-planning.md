---
tags:
  - vxrail
description: "Plan a VxRail update: choose the version, read the Update Advisor Report, check time and capacity, and prepare backups and people."
---
# VxRail — Upgrade Planning

<div class="kb-summary">
Plan the update before you book a date.

*Applies to: Dell VxRail 8.0*
</div>

## Before you begin

You need access to VxRail Manager, vCenter and [Dell Support](https://www.dell.com/support), and a linked support account.

## The plan

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Write down\nwhat runs now"
b: "Choose the version,\nread its notes"
c: "Read the Update\nAdvisor Report"
d: "Anything red?"
f: "Fix it first"
e: "Book the date"
a -> b -> c -> d
d -> f: "yes"
f -> c
d -> e: "no"
```

**1. What runs now?** VxRail version, node models, open alarms and open Dell cases.

**2. Which version?** Read Dell's release notes: known problems, special steps, and which version you can come from. **Some 17G nodes need TPM steps first.**

**3. What does the report say?** The **Update Advisor Report** in VxRail Manager shows if the cluster is ready, how long it will take, the last backup, and links for each problem. Without internet, load two small files from Dell first. See [Bundles](bundle-management.md).

**4. Is there room?** The nodes restart **one after the other**. The rest must carry all VMs in that time.

**5. Other products?** Backup, NSX and site recovery must support the new version. See [Compatibility](../../../reference/interoperability/index.md).

## Before you book

- [ ] Report is green, or each problem has an owner
- [ ] Backup of **VxRail Manager** and **vCenter** is planned for the same day
- [ ] The time from the report fits, with reserve
- [ ] Application owners and the backup team know it
- [ ] Someone can open a Dell case during the work

Sources: Dell's VxRail 8.0.x Administration Guide and Release Notes, from Dell Support. Nothing here was run on a real system.

## See also

- [Check before the update](pre-checks.md)
- [Run the update](../operations/install-upgrade.md)
