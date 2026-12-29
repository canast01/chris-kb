---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Fix common PowerPath problems: dead paths, missing disks, wrong policy, license trouble, unstable paths and lost settings."
---
# PowerPath — Common Issues

<div class="kb-summary">
What to check when paths are dead, disks are missing, or settings are wrong.

*Applies to: PowerPath*
</div>

```d2
direction: down
q: "What do the dead paths share?" {shape: diamond}
h: "Same adapter"
p: "Same array port"
d: "Same disk"
h1: "Check cable, optic and switch port"
p1: "Check the array port and zoning"
d1: "Check that the array still shares it"
q -> h -> h1
q -> p -> p1
q -> d -> d1
```

!!! danger "`powermt restore` is a change, not a check"
    It tests paths and **changes their state**. If a working path fails its test, PowerPath **marks it dead**, and may mark other paths on the same adapter and port dead too. It also tries to bring back dead storage devices. If they died because of write errors, more writes could make the damage worse. It **doesn't bring back saved settings**.

    **Never run it automatically at startup.** Find and fix the cause first. Then use it only in an approved change, with Dell's guide for your version.

## Before you begin

- **Access:** use your own account, with `sudo` or Administrator rights only when you need them
- **Guide:** have Dell's PowerPath guide for your **exact** version and operating system
- **List:** have a trusted list of the devices and paths this server should have
- **Testing:** the commands match Dell's PowerPath guides, but **weren't run on a real system**. The older guides we checked cover Linux and versions 5.2 and 5.3, so check your own version

## Dead paths

**What you see:** `powermt display dev=all` shows `dead` for one or more paths.

1. Check that every disk still has a working path. If not, go to [All paths are dead](#all-paths-are-dead).
2. Stop planned work on the paths that still work.
3. Find what the dead paths share. The diagram shows where to look.
4. On Linux, check the adapter ports:

    ```bash
    grep . /sys/class/fc_host/host*/port_name /sys/class/fc_host/host*/port_state
    ```

    ```text title="Expected output"
    /sys/class/fc_host/host0/port_name:0x2100000000000001
    /sys/class/fc_host/host0/port_state:Online
    ```

5. Ask the SAN team to check the switch port, optic, cable, zoning and login. Ask the storage team to check the array port.
6. Fix the cause. Work on **one path at a time**.
7. Wait a few minutes, and check again. If the path stays dead, use Dell's steps for your version or contact Dell Support.

## All paths are dead

**The apps have already lost this disk.** Follow [First response](../operations/common-issues.md#if-the-apps-have-lost-their-disks).

!!! danger "Don't reset adapters to get paths back"
    Red Hat says that an LIP (`issue_lip`) is essentially a **bus reset**. Other disks may still work through the same adapter, and a reset could cut those too. See [Red Hat's guide](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/7/html/storage_administration_guide/scanning-storage-interconnects).

Look for these causes **without changing anything**:

- **Array:** someone removed the server's access to the disk
- **Switch:** a zoning change, or a port that's down
- **Server:** both adapters are down

## A new disk doesn't show up

Check in this order:

1. **Array:** is the disk ready, and shared with this server's adapters?
2. **Switch:** can the adapter and the array port see each other?
3. **Server:** does Linux see it? `lsblk -S` lists the disks. If not, look for new disks as in [Add a new disk](../operations/procedures.md#add-a-new-disk-linux).
4. **PowerPath:** if Linux sees it and PowerPath doesn't, run `powermt config` in an approved change.

## Fewer paths than expected

A missing path is **as serious as a dead one**, and it's easier to overlook. Compare with your list, then find which adapter or array port is missing. Check whether an adapter was turned off: `powermt display hba_mode` (Linux and UNIX).

## Wrong policy

Compare the policy with the [default for the array](../operations/procedures.md#change-the-policy). `BasicFailover` can mean that the license is missing, so run `powermt check_registration` first.

## License problems

`powermt check_registration` shows if the license is valid. If it isn't, get the key from the license owner. See the [license commands](../operations/cli-reference.md#license-commands).

## A path keeps failing and coming back

The usual cause is a bad cable, optic or port. On Linux, read the error counts twice, a few minutes apart:

```bash
grep . /sys/class/fc_host/host*/statistics/link_failure_count
grep . /sys/class/fc_host/host*/statistics/loss_of_signal_count
```

```text title="Expected output"
/sys/class/fc_host/host0/statistics/link_failure_count:0x2
```

If a count **goes up**, ask the SAN team to check that link. Before anyone unplugs it, make sure that every disk works through another adapter.

## Two multipath tools

**What you see:** `multipath -ll` lists disks that PowerPath also manages. Two tools on one disk can cause errors.

**Don't stop or reload `multipathd` on a live server.** Something may be using its devices. Find out which device names the apps, `/etc/fstab` and the volume groups use. Then plan downtime, and follow Dell's steps to turn off Linux multipath. They include rebuilding the startup image and a restart.

## Settings are gone after a restart

Someone probably changed them without `powermt save`. Compare them with your [backup](../operations/backup-restore.md#bring-settings-back). Fix them in an approved change, check every path, and then save.

## PowerPath doesn't start

This often follows a kernel update, when the new kernel isn't supported. **Don't start it by hand, load its driver or restart the server again** while disks are missing. Save the logs and contact Dell Support.

## See also

- [Diagnostics](diagnostics.md)
- [Escalation](escalation.md)
- [Health checks](../operations/health-checks.md)
