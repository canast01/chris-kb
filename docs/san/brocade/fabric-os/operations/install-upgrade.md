---
tags:
  - operations
  - san
description: "Upgrade Brocade Fabric OS: check the path, back up, run firmwaredownload on one switch at a time, check it, and know the way back."
---
# Fabric OS — Firmware Upgrade

<div class="kb-summary">
Upgrade one switch at a time, one fabric at a time, and know the way back.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
r: "Read the release notes\nand the allowed steps"
b: "Backup, and check\npaths on the other fabric"
d: "firmwaredownload\non ONE switch"
c: "Check. Then the next\nswitch of this fabric"
w: "Wait some days"
o: "Now the other fabric"
r -> b -> d -> c -> w -> o
```

!!! note "What was checked"
    Commands were checked against Broadcom's Fabric OS 9.2.x command reference. Nothing here was run on a real switch. Options can differ in other versions, so check yours with `help <command>`. On a director, `<port>` means slot and port, such as `3/12`.

## Before you begin

- [ ] The [release notes](../release-notes.md) allow the step from your version. **You often need a version in between**
- [ ] Your switch model is supported by the new version
- [ ] Servers, storage and SANnav support it too
- [ ] Every server has working paths on the **other** fabric
- [ ] A new [backup](backup-restore.md) of the switch
- [ ] `mapsdb --show` says `HEALTHY`, and there are no old problems

Two known steps ([Broadcom](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/firmwareDownload_922.html)): from 8.2.x you must go through **9.0.x** before 9.1.x. For 10.x, read the [list of blockers](../release-notes.md#version-history) first.

## Upgrade One Switch

1. **Directors only:** check that both control processors are in step. It must say `HA State synchronized`:

    ```bash
    hashow
    ```

2. Write down the version now:

    ```bash
    firmwareshow
    ```

3. Start it **without options**. It asks for the server, the user, the path and the password:

    ```bash
    firmwaredownload
    ```

    Read the message before you answer *yes*. It says if traffic will be interrupted.

4. Watch it. The copy alone can take 30 minutes. On the switch your login ends once, because it restarts its software:

    ```bash
    firmwaredownloadstatus
    ```

5. When it's done, both partitions show the **same** new version:

    ```bash
    firmwareshow
    ```

6. Do the [checks after a change](health-checks.md#before-and-after-a-change). Only then start the next switch.

!!! danger "Don't use `-s` for a normal upgrade"
    `-s` means *single CP*, and **not** *server*. On a director it upgrades only one control processor, and it turns the automatic restart off. The default keeps traffic running by doing both, one after the other. Never put the password in the command.

## Going Back

There's no undo button after a normal upgrade: the new version is [copied over the old one](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/firmwareCommit.html) by itself.

| Situation | Way back |
|---|---|
| Normal upgrade | Run `firmwaredownload` again with the old version. **Check in the release notes that this is allowed** |
| Upgrade with the automatic copy off (`-s -b -n`) | `firmwarerestore` goes back, or `firmwarecommit` keeps the new one. Both decide for good |

[`firmwarerestore`](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/firmwareRestore.html) restarts the switch, and it only works if the automatic copy was off.

## Replace a Switch

See [Replace a Switch](backup-restore.md#replace-a-switch).

## Verify

- `firmwareshow` shows the new version, on both partitions and both control processors
- `fabricshow` and `islshow` list everything again
- The servers have all their paths, on both fabrics

## See also

- [Release Notes](../release-notes.md)
- [Backup and Restore](backup-restore.md)
- [Upgrade many switches with SANnav](../../sannav/operations/procedures.md#update-switch-firmware)
