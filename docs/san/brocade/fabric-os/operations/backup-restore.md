---
tags:
  - operations
  - san
description: "Save the settings of a Brocade switch with configupload, restore them with configdownload, and replace a broken switch."
---
# Fabric OS — Backup and Restore

<div class="kb-summary">
Save the settings of a switch, restore them, and replace a broken switch.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
u: "Backup\nconfigupload"
s: "File on a server\noutside the SAN"
n: "New switch,\nnot connected yet"
d: "Restore\nconfigdownload, reboot"
c: "Check, then\nconnect the links"
u -> s -> n -> d -> c
```

!!! note "What was checked"
    Commands were checked against Broadcom's Fabric OS 9.2.x command reference. Nothing here was run on a real switch. Options can differ in other versions, so check yours with `help <command>`. On a director, `<port>` means slot and port, such as `3/12`.

## Before you begin

- A server that takes files with SCP or SFTP. **It must not get its own disks from this SAN**
- A login with rights for the whole chassis
- The files contain details of your network. Limit who can read them

## Make a Backup

```bash
# Is Virtual Fabrics on?
fosconfig --show

# All settings, and the zoning. It asks for the password
configupload -all -scp "<server>,<user>,/backups/<switch>_<date>.txt"

# Only with Virtual Fabrics: the second file, which it needs too
configupload -vf
```

It worked when you see `configUpload complete`. Then check on the server that the file is there, and that it isn't empty.

**The backup contains only saved zoning.** If someone is in the middle of a change (`cfgtransshow`), wait. Don't run `cfgsave` for them.

| When | Keep |
|---|---|
| Every week, by a [script](scripts.md#backup-with-ansible) | 6 months |
| Before each change | Until the change is closed |
| Before and after an upgrade | Until the next upgrade |

These times are our suggestion.

## What Isn't in the File

- **Trunks to servers** (F_Port trunking) [aren't saved](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/configUpload_922.html). Write them down
- The **name, IP address and security settings** of the switch aren't restored
- **Own roles** must be made again

**Never edit the file by hand.** Broadcom warns that this skips safety checks, and the result can't be predicted.

## Restore

!!! danger "A restore stops the switch"
    Except for SNMP and MAPS settings, the switch [must be turned off](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/configDownload_922.html) first. **To undo one zoning change, don't restore.** Change the zoning back with [zoning commands](procedures.md#change-or-remove-a-zone).

1. Check that every server has working paths on the other fabric.
2. Turn the switch off, and load the files. With Virtual Fabrics, the `-vf` file comes **first**:

    ```bash
    switchdisable
    configdownload -vf
    configdownload -all -scp "<server>,<user>,/backups/<file>"
    ```

3. It says `configDownload complete`. **Always restart the switch now**, even if it doesn't ask for it.
4. Compare the settings with your notes before you connect anything.

**Old zoning can remain.** It's only replaced if the file says `clear:` just before its zoning part. So restore to an empty switch.

## Replace a Switch

1. Use the same model, and a Fabric OS version that accepts the file. **Don't connect it to the fabric yet.**
2. Set the IP address and the name, as on the old one.
3. Restore the files as above, and restart it.
4. Check:

    ```bash
    switchshow      # domain ID, and Online
    cfgshow         # the same zoning as the fabric
    defzone --show  # the same as the other switches
    ```

5. Turn the old switch off. Two switches with the same domain ID [can't join one fabric](../troubleshooting/common-issues.md#the-fabric-has-split).
6. Connect the links between the switches. `fabricshow` lists it.
7. Connect servers and storage **to the same ports as before**, and do the parts that weren't in the file.

Licences belong to one switch. Ask your supplier to move them.

## Verify

- `fabricshow` and `islshow` show everything
- `cfgactvshow` is the same on all switches
- All servers have all their paths
- Make a new backup

## See also

- [Procedures](procedures.md)
- [Firmware Upgrade](install-upgrade.md)
- [Scripts](scripts.md)
