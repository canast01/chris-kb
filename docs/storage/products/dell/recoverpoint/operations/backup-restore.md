---
tags:
  - dell
  - operations
description: "What RecoverPoint protects and what it does not, how to mark a good moment with a bookmark, and how to get files back safely."
---
# RecoverPoint — Backup & Restore

<div class="kb-summary">
What RecoverPoint protects and what it does not, how to mark a good moment, and how to get files back safely.

*Applies to: RecoverPoint 5.x*
</div>

**RecoverPoint isn't a backup.** You can go back in time, but only as far as the journal reaches: often hours or days. Keep a normal backup too, on another system.

## Before you begin

- **Two products:** *RecoverPoint* (classic, with appliances called RPAs) and *RecoverPoint for VMs* (RP4VMs). Menus and commands differ
- **Access:** an account for RecoverPoint. Changes on hosts or storage need their owners
- **Approval:** each step that switches, tests or stops something needs it

## Mark a Good Moment

A *bookmark* gives a moment a name, so that you find it again. Make one before each risky change:

```bash
ssh <cluster-mgmt-ip> -l admin      # the prompt is "RPA cluster>"
bookmark_image groups=<group> bookmark=before-patch consistency_type=crash_consistent
get_images group=<group>
```

- *Crash-consistent* looks like after a power failure. Most databases can start from it
- **A bookmark can disappear** when the journal is full and old changes are removed. So check that it's still there

## Get Files Back

This doesn't change production:

1. [Test a copy](procedures.md#test-a-copy), and choose the moment **before** the mistake.
2. Mount the volume on a test server.
3. Copy the files to another place. **Do this before you finish the test.**
4. Finish the test.
5. Let the owner check the files, then put them back.

## Go Back Completely

Setting a whole group back to an old moment **loses everything after it**. Get the approval of the data owner. Use Dell's guide for your version, or call Dell. See [Failover and Failback](procedures.md#failover-and-failback).

## Save the Settings

Write these down after each change, and keep them on another system:

- Groups, copies, volumes and journals, with their sizes
- RPO and policies of each group
- Addresses, versions and licenses

**Admin → System Analysis Tools → Collect System Information** makes a package for Dell. It's for support, and not a backup to restore from.

## Verify

- [ ] A test of an important group worked this quarter
- [ ] The journal reaches back as far as agreed
- [ ] The normal backup is good too, **with a test restore**

Nothing here was run on a real system.

## See also

- [Procedures](procedures.md)
- [Health Checks](health-checks.md)
- [Common Issues](../troubleshooting/common-issues.md)
