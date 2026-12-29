---
tags:
  - dell
  - operations
description: "Plan a PowerPath upgrade: check support, save settings, stop what uses the disks, upgrade and compare every path."
---
# PowerPath — Install and Upgrade

<div class="kb-summary">
Plan a PowerPath upgrade without losing disks: what to check, save, stop and compare.

*Applies to: PowerPath on Linux; other systems differ*
</div>

```d2
direction: down
s: "Dell supports this exact mix?" {shape: diamond}
n: "Stop"
b: "Save settings, license and path list"
a: "Stop apps, unmount disks"
u: "Upgrade"
c: "Same devices, all paths alive?" {shape: diamond}
r: "Start the apps"
x: "Go back with Dell's steps" {shape: hexagon}
s -> n: "no"
s -> b: "yes"
b -> a -> u -> c
c -> r: "yes"
c -> x: "no"
```

!!! danger "`powermt restore` is a change, not a check"
    It tests paths and **changes their state**. If a working path fails its test, PowerPath **marks it dead**, and may mark other paths on the same adapter and port dead too. It also tries to bring back dead storage devices. If they died because of write errors, more writes could make the damage worse. It **doesn't bring back saved settings**.

    **Never run it automatically at startup.** Find and fix the cause first. Then use it only in an approved change, with Dell's guide for your version.

## Before you begin

- **Access:** use your own account, with `sudo` or Administrator rights only when you need them
- **Guide:** have Dell's PowerPath guide for your **exact** version and operating system
- **List:** have a trusted list of the devices and paths this server should have
- **Testing:** the commands match Dell's PowerPath guides, but **weren't run on a real system**. The older guides we checked cover Linux and versions 5.2 and 5.3, so check your own version

## Find the right version

Don't trust version lists on this or any other site. Check these before **every** PowerPath, kernel, driver or array upgrade:

1. **Dell's E-Lab Navigator** (`https://elabnavigator.dell.com`): does Dell support your PowerPath version with your exact system, kernel, adapter and array?
2. **The release notes** for the new version: known bugs, the versions you can upgrade from, and whether you need a restart.

**Check PowerPath before a kernel update too.** If the new kernel isn't supported, the server may start without its PowerPath disks.

## Before the upgrade (Linux)

1. Plan downtime. Dell's Linux guide has you stop everything that uses the disks.
2. Have a tested backup of the **data**.
3. Run the [health check](health-checks.md). **Don't upgrade with dead or missing paths.**
4. [Back up the settings](backup-restore.md#back-up), the license file and the path list to another system.
5. Save the settings with `powermt save`. The guide says that unsaved settings aren't carried over.
6. Stop the apps. Unmount the file systems on PowerPath disks, and turn off their volume groups.
7. Check that nothing still uses the disks. `lsof` shows open files and devices.

**If the server starts from a SAN disk, use Dell's separate steps for that.** The normal steps can leave it unable to start.

## Upgrade (Linux)

Get the package from Dell's support site and check its checksum. Then:

```bash
powermt version
rpm -Uvh <package-file>.rpm
```

```text title="Expected output"
Output varies by version. Follow any message about a restart.
```

Then follow Dell's guide to start PowerPath. If your own settings are missing, load them with `powermt load`.

## After the upgrade

1. Check the version and the license.
2. Compare **every** device ID, name and path with your list.
3. Mount the disks, start the apps, and have their owners check the data.
4. Restart the server once **in the same window**, and check again.

## Go back

Have these steps ready **before** you start. The guide says that removing PowerPath keeps its settings in `/etc/emc/archive`. Use the steps for your version, because the new version may have changed those files.

## Remove PowerPath from a server

This changes how the server sees its disks. Plan downtime, and use Dell's steps to move to another multipath tool.

## See also

- [Procedures](procedures.md)
- [Backup and restore](backup-restore.md)
- [Release notes](../release-notes.md)
