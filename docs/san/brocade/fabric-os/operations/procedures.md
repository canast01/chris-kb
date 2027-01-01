---
tags:
  - operations
  - san
description: "Brocade tasks step by step: add and remove zones safely, turn ports on and off, connect a new switch, replace an SFP, and collect files for support."
---
# Fabric OS — Procedures

<div class="kb-summary">
Zoning, ports, links and new switches, step by step.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
b: "1. Backup"
a: "2. Names for the ports\nalicreate"
z: "3. Zone\nzonecreate, cfgadd"
c: "4. Look at the change\ncfgshow --transdiffsonly"
e: "5. Make it active\ncfgenable"
s: "6. Check on the server"
b -> a -> z -> c -> e -> s
```

!!! note "What was checked"
    Commands were checked against Broadcom's Fabric OS 9.2.x command reference. Nothing here was run on a real switch. Options can differ in other versions, so check yours with `help <command>`. On a director, `<port>` means slot and port, such as `3/12`.

## Before you begin

- [ ] You're on the **right fabric**: check the name in the prompt
- [ ] A new [backup](backup-restore.md) exists
- [ ] Nobody else is changing the zoning: `cfgtransshow --opentrans`
- [ ] The servers have working paths on the **other** fabric

Do one fabric, check it, and only then the other one.

## Add a Zone

A zone says who may talk to whom. Use **one server port per zone**, with the storage ports that it needs.

```bash
# 1. Find the server port. It must be logged in to the fabric
nodefind 10:00:00:00:c9:ab:cd:ef

# 2. Give the ports a name. Skip those that have one: alishow "<name>"
alicreate "srv01_p1", "10:00:00:00:c9:ab:cd:ef"
alicreate "array1_ctA_p1", "52:4a:93:7c:00:00:00:01"

# 3. Make the zone, and add it to the configuration that is active now
zonecreate "z_srv01_p1_array1", "srv01_p1; array1_ctA_p1"
cfgadd "cfg_fabA", "z_srv01_p1_array1"

# 4. Look at your change. It must show only this
cfgshow --transdiffsonly

# 5. Make it active in the whole fabric. This also saves it
cfgenable "cfg_fabA"
```

6. `cfgactvshow` lists the new zone.
7. Rescan on the server, and count its paths.
8. Do the same on the other fabric, with the **other** port of the server.

!!! danger "Use the name of the active configuration"
    `cfgenable` **replaces** all active zoning in the fabric. With the wrong name, other servers lose their storage. The right name is in `cfgactvshow`, at the top.

**If step 4 shows more than your change, stop.** `cfgtransabort` throws the open change away. Ask who made the other one.

**Peer zone:** several servers and one storage port in one zone. The servers see the storage, but not each other. The storage port is the *principal*:

```bash
zonecreate --peerzone "pz_array1_ctA_p1" -principal "52:4a:93:7c:00:00:00:01" -members "10:00:00:00:c9:ab:cd:ef; 10:00:00:00:c9:ab:cd:f0"
```

## Change or Remove a Zone

```bash
zoneadd    "z_srv01_p1_array1", "array1_ctB_p1"     # add a port
zoneremove "z_srv01_p1_array1", "array1_ctB_p1"     # take a port out
```

To remove a whole zone, first make sure that **the server doesn't use this storage any more**:

```bash
cfgremove  "cfg_fabA", "z_srv01_p1_array1"
zonedelete "z_srv01_p1_array1"
```

Then steps 4 and 5 from above. Without `cfgenable`, nothing changes for the servers.

## Turn a Port Off or On

| Command | What it does |
|---|---|
| `portdisable <port>` | Off until the port is turned on, or the switch restarts |
| `portcfgpersistentdisable <port>` | Off, and [stays off](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/portCfgPersistentDisable.html) after a restart |
| `portenable <port>`, `portcfgpersistentenable <port>` | On again. Use the one that fits |
| `portdecom <port>` | Turns a **link between switches** off [without losing data](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/portDecom.html). Needs a second link, and the *lossless* setting on both switches. Turn it on again with `portcfgpersistentenable` |

A range looks like this: `portdisable 4-8`, or `portdisable 2/4-8` on a director.

**Before you turn a port off,** find out what's on it with `portshow <port>`, and check that it has another path.

## Replace an SFP

1. Save `portshow`, `sfpshow` and `porterrshow` for the port.
2. Turn the port off. For a link between switches, use `portdecom <port>`.
3. Change the SFP. The switch stays on. **Never look into an optic or a fibre.**
4. Turn the port on, and check `sfpshow <port>`. After `portdecom`, use `portcfgpersistentenable <port>`.
5. Look at `porterrshow` twice, 10 minutes apart. The numbers must not go up.

## Connect Two Switches

1. Connect the cable. `switchshow` shows `E-Port` on both sides.
2. `islshow` lists the link with the right speed.
3. Links side by side in the same port group become one **trunk** by themselves, if you have the licence. Check with `trunkshow`.
4. If they don't, `trunkdebug <port1> <port2>` [says why](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/trunkDebug.html).

!!! warning "These interrupt the port"
    `portcfgtrunkport` and `portcfgspeed` [turn the port off and on](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/portCfgTrunkPort.html). Leave `portcfgislmode` alone: it's **off** by default, it stops trunking, and it isn't faster.

For long distances, see `portcfglongdistance`. The modes today are `L0`, `LE` (up to 10 km), `LD` and `LS`. Look at the buffers with `portbuffershow`.

## Add a Switch to a Fabric

**Set it up completely before you connect it.** A switch with old zoning or a wrong setting can split the fabric.

1. The version fits the fabric: `firmwareshow`.
2. It has no zoning of its own: `cfgshow` is empty. If it isn't, find out where the switch comes from.
3. The default zone is the same as in the fabric: `defzone --show`.
4. Set a **free** domain ID, and make it fixed. This takes all its ports offline:

    ```bash
    switchdisable
    configure          # Fabric parameters: yes. Set Domain, and Insistent Domain ID Mode: yes
    switchenable
    ```

5. Leave the other fabric parameters as they are in the fabric. Time-outs and buffer credits [must match](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/configure.html) on all switches.
6. Connect one link. `fabricshow` lists the new switch, and `cfgactvshow` on it shows the zoning of the fabric.
7. Connect the second link.

## Collect Files for Support

`supportsave` asks where to send them. **Do it before you restart anything.** See [Escalation](../troubleshooting/escalation.md).

## Test a Port

!!! danger "Tests stop traffic"
    `portloopbacktest` [can't run on a switch in use](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/portLoopbackTest.html): it needs the **whole chassis** switched off. For one link or optic, use a [D_Port test](../troubleshooting/diagnostics.md#step-2-the-port) in a maintenance window.

## Accounts and Security

See [Access Control](../security/access-control.md) and [Authentication](../security/authentication.md).

## Verify

- `cfgactvshow` shows what you planned, and nothing else changed
- `fabricshow` lists every switch
- Each server has all its paths, on both fabrics

## See also

- [Backup and Restore](backup-restore.md)
- [CLI Reference](cli-reference.md)
- [Zoning with SANnav](../../sannav/operations/procedures.md#change-zoning)
