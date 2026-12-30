---
tags:
  - san
  - operations
description: "Back up Cisco MDS settings to another system, put back a zone, and rebuild a switch after a failure."
---
# Cisco MDS — Backup and Restore

<div class="kb-summary">
How to save the settings of a switch, and use them again.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: down
q: "What did you lose?" {shape: diamond}
a: "A zone: put it back\nfrom the saved output"
b: "An unsaved change:\nmake it again"
c: "The whole switch:\nrebuild it, unplugged"
q -> a
q -> b
q -> c
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.

## Before you begin

- **Access:** `network-admin` to restore. A backup needs a role that can read the running configuration, and `network-operator` **can't**
- **Changes:** a backup changes nothing on the switch. **A restore can stop traffic**
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own
- **Protect the files:** they contain password hashes and the map of your storage network

## Running and Startup

| Name | What it is |
|---|---|
| `running-config` | What the switch does now. **Lost at a restart** |
| `startup-config` | What it loads when it starts |

Save after every change that works:

```text
copy running-config startup-config
```

To save on every switch in the fabric: `copy running-config startup-config fabric`. This also saves other people's changes.

## Make a Backup

**A saved startup-config is not a backup.** If the switch dies, it's gone. Copy it to another system:

```text
copy running-config scp://<user>@<server>/<path>/<switch>-running.txt
```

Use `scp` or `sftp`. `tftp` and `ftp` send everything in plain text.

**Every night:** let a server fetch it with the [backup script](scripts.md#back-up-the-settings). It keeps only complete backups. Also make one before every change and upgrade.

Keep these with it:

- [ ] `show zoneset active`, `show device-alias database` and `show flogi database`
- [ ] `show version`, `show module` and `show license`
- [ ] License files, and the images of the version that you run
- [ ] A list of domain IDs, and which cable goes where

## Put Back One Zone

You don't need to restore the whole switch.

1. Open the saved `show zoneset active` from before the change
2. Compare it with what's active now
3. Create the missing zone again, with the same members
4. Add it to the zoneset and activate it. See [Add a Zone](procedures.md#add-a-zone)

## Rebuild a Switch

!!! danger "Never do this on a switch that's connected"
    `write erase` and `reload` remove everything and stop all traffic. Unplug the links to other switches first. A switch with old zones or a used domain ID can disturb the fabric.

1. Unplug it from the fabric, and use the console
2. Install the **same NX-OS version** as before
3. Install the licenses. A new switch may need new ones
4. If the switch has old settings, erase them:

    ```text
    write erase
    reload
    ```

5. Do the first setup, with only the management address
6. Copy the backup to the switch, and load it:

    ```text
    copy scp://<user>@<server>/<path>/<switch>-running.txt bootflash:restore.txt
    copy bootflash:restore.txt running-config
    ```

7. Read every error on the screen. Lines for missing modules or licenses fail
8. Set passwords and keys again if they don't work
9. Compare it with the fabric, then connect it. See [Compare, Then Connect](../deploy/index.md#8-compare-then-connect)
10. Save with `copy running-config startup-config`

Loading a file **adds** to what's there. It doesn't remove settings that aren't in the file. That's why Cisco's way back to an old configuration starts with an erased switch. More: [Configuration files](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fundamentals/cisco-mds-9000-nx-os-fundamentals-configuration-guide-9x/working_with_configuration_files.html).

**A new switch has another WWN.** Fabric binding, port security and IVR settings that name the old one need a change.

!!! note "No checkpoint"
    Nexus switches have `checkpoint` and `rollback`. In the MDS guides that we read, Cisco only describes the way above. Don't build your plan on `checkpoint`.

## Test Your Backup

Twice a year, load a backup on a **spare switch with nothing connected**. Note how long it took and what was missing.

## Verify

- The newest backup is from last night, and it isn't empty
- `show running-config diff` is empty
- After a restore: zones, VSANs, domain ID and logins are the same as in the saved files

## See also

- [Scripts](scripts.md)
- [Procedures](procedures.md)
- [Deploy](../deploy/index.md)
