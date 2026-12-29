---
tags:
  - dell
  - operations
description: "What to do in the first minutes when a server loses paths or disks: who to call, what to save, and what not to touch."
---
# PowerPath — First Response

<div class="kb-summary">
What to do in the first minutes when a server loses paths or disks.

*Applies to: PowerPath*
</div>

```d2
direction: down
q: "Can the apps still use their disks?" {shape: diamond}
n: "Call the incident lead and Dell NOW" {shape: hexagon}
y: "Protection is lower. Act today"
o: "Other servers too?" {shape: diamond}
sw: "Look at the switch or the array"
h: "Look at this server's adapter or cable"
q -> n: "no"
q -> y: "yes"
n -> o
y -> o
o -> sw: "yes"
o -> h: "no"
```

!!! danger "`powermt restore` is a change, not a check"
    It tests paths and **changes their state**. If a working path fails its test, PowerPath **marks it dead**, and may mark other paths on the same adapter and port dead too. It also tries to bring back dead storage devices. If they died because of write errors, more writes could make the damage worse. It **doesn't bring back saved settings**.

    **Never run it automatically at startup.** Find and fix the cause first. Then use it only in an approved change, with Dell's guide for your version.

## Before you begin

- **Access:** use your own account, with `sudo` or Administrator rights only when you need them
- **Guide:** have Dell's PowerPath guide for your **exact** version and operating system
- **List:** have a trusted list of the devices and paths this server should have
- **Testing:** the commands match Dell's PowerPath guides, but **weren't run on a real system**. The older guides we checked cover Linux and versions 5.2 and 5.3, so check your own version

## If the apps have lost their disks

1. **Call** the incident lead, the app owners, the storage and SAN teams, and Dell Support. Don't finish the checks first.
2. **Don't restart** the server, PowerPath or the adapters. Don't format, repair or write to any disk. The data may still be there.
3. Stop any planned work on the SAN, the array and this server.
4. Save the facts (below), but only if that doesn't delay the call.
5. Before an app starts again, have its owner check the data.

## If the apps still work

1. **Stop all planned work** on the paths that are left. They now carry everything.
2. Save the facts.
3. Find what the dead paths have in common: the same adapter, switch or array port.
4. Go to [Common issues](../troubleshooting/common-issues.md).

## Save the facts

These commands only read:

```bash
powermt display
powermt display dev=all
powermt display ports
powermt check_registration
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Write down:

- When it started, and what changed before that
- Which disks have dead paths, and how many paths still work
- Whether other servers have the same problem

## See also

- [Common issues](../troubleshooting/common-issues.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
- [Escalation](../troubleshooting/escalation.md)
