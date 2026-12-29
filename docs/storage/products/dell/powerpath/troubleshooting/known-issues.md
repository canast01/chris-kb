---
tags:
  - dell
  - troubleshooting
  - powerpath
  - known-issues
description: "PowerPath behavior that can mislead you, and where to find the real bug list for your exact version."
---
# Dell PowerPath — Known Issues

<div class="kb-summary">
Behavior that can mislead you, and where to find real bugs for your exact version.

*Applies to: PowerPath*
</div>

```d2
direction: down
w: "Command shows no dead paths"
q: "Is every device on your list there?" {shape: diamond}
g: "Good"
m: "A missing path isn't shown as dead"
e: "The command may have failed"
w -> q
q -> g: "yes"
q -> m: "some are missing"
q -> e: "no output"
```

## Before you begin

- **Access:** use your own account, with `sudo` or Administrator rights only when you need them
- **Guide:** have Dell's PowerPath guide for your **exact** version and operating system
- **List:** have a trusted list of the devices and paths this server should have
- **Testing:** the commands match Dell's PowerPath guides, but **weren't run on a real system**. The older guides we checked cover Linux and versions 5.2 and 5.3, so check your own version

## Where to find real bugs

**This page doesn't list bugs by number.** The old list here had no Dell source, so we removed it. Look in:

1. **The release notes** for your exact PowerPath version, under known problems and limits
2. **Dell's E-Lab Navigator**, to see if Dell supports your mix of system, kernel, adapter and array
3. **Dell Support**, if you still aren't sure

## Things that can mislead you

| What you see | What it really means |
|---|---|
| No `dead` paths | A **missing** path isn't listed at all. Compare with your list |
| Four paths, all `alive` | They could all use **one** adapter. Look at the `###` column |
| `powermt check` sounds like a test | It offers to **remove** dead paths |
| `powermt restore` sounds like a backup command | It tests paths. `powermt load` brings back settings |
| A path is dead after `powermt disable hba` | That's normal. The command turned it off |
| The same disk has different names on two servers | That can happen. Compare the **Logical device ID** |
| The apps work | The disk may be on its **last** path |

## After a system update

A new kernel can leave PowerPath unable to start. Check Dell's support list **before** you update. See [Install and upgrade](../operations/install-upgrade.md).

## See also

- [Common issues](common-issues.md)
- [Release notes](../release-notes.md)
