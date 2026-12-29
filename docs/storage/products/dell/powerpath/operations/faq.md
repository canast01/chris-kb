---
tags:
  - dell
  - operations
  - faq
description: "Short answers about PowerPath: dead paths, restore and load, policies, upgrades and backups."
---
# PowerPath — FAQ

<div class="kb-summary">
Short answers about dead paths, policies, upgrades and saved settings.

*Applies to: PowerPath*
</div>

```d2
direction: right
a: "App: one disk"
p: "PowerPath"
x: "Path 1"
y: "Path 2"
s: "Array" {shape: cylinder}
a -> p
p -> x -> s
p -> y -> s
```

!!! danger "`powermt restore` is a change, not a check"
    It tests paths and **changes their state**. If a working path fails its test, PowerPath **marks it dead**, and may mark other paths on the same adapter and port dead too. It also tries to bring back dead storage devices. If they died because of write errors, more writes could make the damage worse. It **doesn't bring back saved settings**.

    **Never run it automatically at startup.** Find and fix the cause first. Then use it only in an approved change, with Dell's guide for your version.

## Versions

**Q: Which version should I use?**
A: The one that Dell's E-Lab Navigator lists for your exact system, kernel, adapter and array. The newest isn't always the right one. See [Release notes](../release-notes.md).

**Q: How do I see my version?**
A: Run `powermt version`.

## Paths

**Q: A path is dead, but the apps still work. Can it wait?**
A: Don't leave it. The disk has lost some protection, and the next fault could stop it. See [Dead paths](../troubleshooting/common-issues.md#dead-paths).

**Q: Will a repaired path come back by itself?**
A: Often, yes. PowerPath tests dead paths from time to time.

**Q: Why does a search for "dead" show nothing?**
A: Either all is well, or the command failed. Look at the full output to know which.

**Q: How many paths should each disk have?**
A: The number in your design, through at least two adapters and two fabrics.

## Settings

**Q: What's the difference between `restore` and `load`?**
A: `restore` tests paths and changes their state. `load` brings back saved settings.

**Q: Which policy is right?**
A: The default for the array: `ad` for PowerMax, PowerStore and VPLEX, `co` for Unity, VNX and CLARiiON, and `so` for Symmetrix.

**Q: Are my settings kept after a restart?**
A: Only if you ran `powermt save`. On AIX, check Dell's guide.

## Changes

**Q: Can I upgrade while apps are running?**
A: Don't plan on it. Dell's Linux guide has you stop everything that uses the disks. See [Install and upgrade](install-upgrade.md).

**Q: Can I use PowerPath and Linux multipath together?**
A: Not for the same disks. See [Two multipath tools](../troubleshooting/common-issues.md#two-multipath-tools).

## See also

- [Procedures](procedures.md)
- [Common issues](../troubleshooting/common-issues.md)
