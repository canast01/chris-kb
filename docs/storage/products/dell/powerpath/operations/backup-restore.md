---
tags:
  - dell
  - operations
description: "Save PowerPath settings, keep a dated copy, and bring them back with powermt load after a problem or rebuild."
---
# PowerPath — Backup and Restore

<div class="kb-summary">
Save PowerPath settings, keep a dated copy, and bring them back after a problem or a rebuild.

*Applies to: PowerPath on Linux; other systems differ*
</div>

**This doesn't back up your data.** It saves only PowerPath's settings, such as the policy and device names.

```d2
direction: right
c: "Settings in use"
f: "Saved settings file" {shape: cylinder}
k: "Dated copy on another system" {shape: cylinder}
c -> f: "save"
f -> c: "load"
f -> k: "copy"
```

!!! danger "`powermt restore` is a change, not a check"
    It tests paths and **changes their state**. If a working path fails its test, PowerPath **marks it dead**, and may mark other paths on the same adapter and port dead too. It also tries to bring back dead storage devices. If they died because of write errors, more writes could make the damage worse. It **doesn't bring back saved settings**.

    **Never run it automatically at startup.** Find and fix the cause first. Then use it only in an approved change, with Dell's guide for your version.

## Before you begin

- **Access:** use your own account, with `sudo` or Administrator rights only when you need them
- **Guide:** have Dell's PowerPath guide for your **exact** version and operating system
- **List:** have a trusted list of the devices and paths this server should have
- **Testing:** the commands match Dell's PowerPath guides, but **weren't run on a real system**. The older guides we checked cover Linux and versions 5.2 and 5.3, so check your own version

## What to keep

| Item | Why |
|---|---|
| Saved settings: `/etc/powermt.custom` or `/etc/powermt_custom.xml` on Linux | Policies, priorities and device names |
| License file: `/etc/emcp_registration` on Linux | To register PowerPath again. **Keep it private** |
| Output of `powermt display dev=all` | Shows which device name belongs to which disk |
| Output of `powermt display options` | The options |

Keep copies on **another system**. The file name depends on the version.

## Back up

Do this before a change and after it, but only when every path is right:

```bash
powermt display dev=all > "$(hostname -s)-paths-$(date +%F).txt"
powermt display options > "$(hostname -s)-options-$(date +%F).txt"
powermt save file=/root/powermt-$(date +%F)
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Open the files and check that they aren't blank. To also save the settings for the next restart, run `powermt save`. It **overwrites** the last saved settings.

## Bring settings back

Do this in an approved change:

1. Save the current settings to a **different** file first.
2. Check that the backup belongs to **this** server.
3. Load it, then compare every device with your list:

```bash
powermt load file=/root/powermt-2026-12-28
powermt display dev=all
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

4. If everything is right, run `powermt save`. If not, **don't save**. Contact Dell Support.

## After a server rebuild

1. Install a PowerPath version that supports the new system.
2. Register the license. See the [license commands](cli-reference.md#license-commands).
3. With the storage team, check that the server can see only **its own** disks.
4. Add the disks with `powermt config`. Match **every** disk ID with your list.
5. Load the saved settings. Device names can change, so check what each app and `/etc/fstab` uses **before** you mount anything.

If the saved settings name disks that no longer exist, **stop**. Don't remove anything. Contact Dell Support.

## Check that it worked

- Each device name still points to the same disk ID
- Every path is `alive`, and the policy is right
- After the next planned restart, the settings are still there

## See also

- [Procedures](procedures.md)
- [Install and upgrade](install-upgrade.md)
- [Health checks](health-checks.md)
