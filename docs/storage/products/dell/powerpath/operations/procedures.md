---
tags:
  - dell
  - operations
description: "PowerPath procedures: check paths before and after SAN work, add a disk, change the policy and save settings safely."
---
# PowerPath — Procedures

<div class="kb-summary">
How to check paths before and after SAN work, add a disk, change the policy and save settings.

*Applies to: PowerPath on Linux; other systems differ*
</div>

```d2
direction: down
a: "Every path alive, and matches the list?" {shape: diamond}
s: "Stop. Find the cause first"
c: "Change ONE path or adapter"
b: "Check every device again" {shape: diamond}
n: "Next path"
x: "Stop. Don't touch the other paths" {shape: hexagon}
a -> s: "no"
a -> c: "yes"
c -> b
b -> n: "all good"
b -> x: "not good"
```

!!! danger "`powermt restore` is a change, not a check"
    It tests paths and **changes their state**. If a working path fails its test, PowerPath **marks it dead**, and may mark other paths on the same adapter and port dead too. It also tries to bring back dead storage devices. If they died because of write errors, more writes could make the damage worse. It **doesn't bring back saved settings**.

    **Never run it automatically at startup.** Find and fix the cause first. Then use it only in an approved change, with Dell's guide for your version.

## Before you begin

- **Access:** use your own account, with `sudo` or Administrator rights only when you need them
- **Guide:** have Dell's PowerPath guide for your **exact** version and operating system
- **List:** have a trusted list of the devices and paths this server should have
- **Testing:** the commands match Dell's PowerPath guides, but **weren't run on a real system**. The older guides we checked cover Linux and versions 5.2 and 5.3, so check your own version

## Check before a change

```bash
powermt version
powermt check_registration
powermt display
powermt display options
powermt display dev=all
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

1. Save the output with the change record.
2. Compare **every** device and path with your list. If one is missing or dead, **stop**.
3. For every device, find a working path that **the work won't touch**. It must use a different adapter, and a different fabric if you have two. Counting the paths isn't enough.
4. Tell the app owners. Make sure the paths that are left can carry the load.

## SAN or cable work

1. Do the checks above on **every** server that uses the port or switch.
2. Change **one** path or adapter at a time.
3. Check that each device still works on its other paths: `powermt display dev=all`.
4. Finish the work. Wait for the adapter to sign in to the switch again.
5. Check every device again. PowerPath also tests dead paths by itself, so a repaired path may come back without any command.
6. If a path stays dead, see [Dead paths](../troubleshooting/common-issues.md#dead-paths). **Don't move on to the next path.**

## Add a new disk (Linux)

First check with the storage team that this disk is **meant for this server**, and write down its ID. Do this in an approved change.

1. Make the server look for new disks. Repeat for each adapter. `host0` is an example:

    ```bash
    echo "- - -" > /sys/class/scsi_host/host0/scan
    ```

    ```text title="Expected output"
    (No output)
    ```

2. Add the new paths to PowerPath, then look at them:

    ```bash
    powermt config
    powermt display dev=all
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

3. Compare the **Logical device ID** with the one from the storage team. Check that every expected path is there and `alive`.
4. Check the system log for new disk errors.
5. If everything is right, save the settings (below).

**Don't format the disk until the ID matches.** The device name alone isn't proof, because it can differ between servers.

## Change the policy

The policy decides how PowerPath shares the work between paths. **Keep the default** unless Dell tells you to change it:

| Array | Default |
|---|---|
| PowerMax, PowerStore, VPLEX | `ad` (adaptive) |
| Unity, VNX, CLARiiON | `co` |
| Symmetrix | `so` |

To put Unity disks back to their default, in an approved change:

```bash
powermt set policy=co class=unity
powermt display dev=all
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Use the short code, not the full name. `co` works only for Unity, VNX and CLARiiON.

## Save the settings

`powermt save` **overwrites** the last saved settings. Save only when every device and path is right. Keep a dated copy first:

```bash
powermt save file=/root/powermt-2026-12-28
powermt save
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The settings are loaded again when the server starts. On AIX, an older Dell guide says that it always starts with the default settings, so check your version.

## Remove a disk or path

**Don't remove paths from this page.** Removing a path that's still in use can cut access to data. Find out what uses the disk, then work with the storage team and Dell Support.

## Verify

- Every device on your list is there, with every path `alive`
- The policy is right for each array
- The apps work, and the system log has no new disk errors

## See also

- [Health checks](health-checks.md)
- [Command reference](cli-reference.md)
- [Common issues](../troubleshooting/common-issues.md)
