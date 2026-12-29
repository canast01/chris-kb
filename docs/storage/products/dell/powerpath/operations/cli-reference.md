---
tags:
  - dell
  - operations
description: "PowerPath powermt commands: which only read, which change the system, and what the output means."
---
# PowerPath — CLI Reference

<div class="kb-summary">
Which `powermt` commands only read, which ones change the system, and what the output means.

*Applies to: PowerPath on Linux and Windows*
</div>

```d2
direction: right
q: "powermt" {shape: diamond}
r: "display, version, check_registration"
c: "config, set, save, load"
d: "restore, disable, check, remove"
r1: "Only read"
c1: "Change the settings"
d1: "Can stop paths" {shape: hexagon}
q -> r -> r1
q -> c -> c1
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

## Commands that only read

| What you want to know | Command |
|---|---|
| Is anything dead? One line for each adapter | `powermt display` |
| Every device and every path | `powermt display dev=all` |
| One device | `powermt display dev=emcpowera` |
| A short list of paths | `powermt display paths` |
| One line for each array port | `powermt display ports` |
| Only one kind of array | `powermt display dev=all class=unity` |
| Options and array types | `powermt display options` |
| Is an adapter turned off? (Linux and UNIX) | `powermt display hba_mode` |
| Is the license valid? | `powermt check_registration` |
| Which version? | `powermt version` |

## Read the output

This example has made-up IDs:

```text
Pseudo name=emcpowera
Logical device ID=1111111111111111111 [LUN 1]
state=alive; policy=CLAROpt; priority=0; queued-IOs=0
==============================================================================
---------------- Host ---------------   - Stor -   -- I/O Path -  -- Stats ---
###  HW Path                I/O Paths    Interf.   Mode    State  Q-IOs Errors
==============================================================================
   1 qla2xxx                   sdd       SP A4     active  alive      0      0
   1 qla2xxx                   sde       SP B4     active  alive      0      0
   2 qla2xxx                   sdf       SP A5     active  alive      0      0
   2 qla2xxx                   sdg       SP B5     active  dead       0      3
```

| Part | What it means |
|---|---|
| `Pseudo name` | The one disk that the server should use |
| `Logical device ID` | The disk's ID. Compare it with the array |
| `###` | The adapter number. You want at least **two** different numbers |
| `Interf.` | The port on the array |
| `Mode` | `active` can carry data. `standby` waits |
| `State` | `alive` works. `dead` doesn't |
| `Errors` | Errors on this path. Compare it with an earlier check |

Here, one path through adapter 2 is dead. The disk still works, but it has less protection.

!!! warning "Don't count words"
    A search for `dead` finds nothing when all is well, **and also when the command fails**. Check every device against your list.

## Commands that change the system

Use these only in an approved change, with Dell's guide.

| Command | What it does | Be careful |
|---|---|---|
| `powermt config` | Adds the disks and paths it finds. For Linux and UNIX | It doesn't remove dead paths |
| `powermt set policy=co class=unity` | Changes how paths share the work | Use the array's [default](procedures.md#change-the-policy) |
| `powermt save` | Saves the settings | It overwrites the last saved settings |
| `powermt save file=<path>` | Saves them to another file | This file isn't loaded at startup |
| `powermt load` | Loads the saved settings again | It replaces the current settings |
| `powermt disable hba=<number>` | Stops **all** paths through one adapter. Not for Windows | Check that every disk has a working path through another adapter |
| `powermt enable hba=<number>` | Turns the adapter's paths on again | Check every path afterwards |
| `powermt restore` | Tests paths and changes their state | See the warning above |

## Commands to leave to Dell Support

- **`powermt check`** isn't a safe check. It offers to **remove** dead paths.
- **`powermt remove`** removes paths, which can cut access to data.

## Commands that don't exist

Older versions of this page listed `display` with the words `dead`, `reg`, `ldev` or `hba`. **They aren't in the Dell guides we checked.** Use the table above.

## License commands

| What you want to do | Command |
|---|---|
| Check the license | `powermt check_registration` |
| Add a license key (Linux) | `emcpreg -install` |

`emcpreg` asks for the key. **Don't put the key in tickets or scripts.**

## See also

- [Procedures](procedures.md)
- [Health checks](health-checks.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
