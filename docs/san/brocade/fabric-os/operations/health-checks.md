---
tags:
  - operations
  - san
description: "A daily look at Brocade switches in six commands, with the good answer for each, and the checks before and after a change."
---
# Fabric OS — Health Checks

<div class="kb-summary">
A daily look at each switch in six commands, with the good answer for each.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
m: "Overall health\nmapsdb --show"
f: "All switches there?\nfabricshow"
i: "All links there?\nislshow"
e: "Errors going up?\nporterrshow"
l: "New messages?\nerrdump"
m -> f -> i -> e -> l
```

!!! note "What was checked"
    Commands were checked against Broadcom's Fabric OS 9.2.x command reference. Nothing here was run on a real switch. Options can differ in other versions, so check yours with `help <command>`. On a director, `<port>` means slot and port, such as `3/12`.

## Before you begin

- **Access:** a login that can only read is enough
- **Have ready:** a list of the switches, links and ports that **should** be there. A missing link isn't shown as an error

## Run This Routine

| Command | Good answer |
|---|---|
| [`mapsdb --show`](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/mapsDb.html) | `Current Switch Policy Status: HEALTHY`. If not, it lists the reasons below |
| [`fabricshow`](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/fabricShow.html) | Every switch on your list. The arrow `>` marks the principal switch, and it's the same one as yesterday |
| [`islshow`](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/islShow_922.html) | Every link on your list, with the right speed. None says `(incompatible)` |
| [`switchshow`](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/switchShow_921.html) | `switchState: Online`, and the ports in use are `Online` |
| [`porterrshow`](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/portErrShow.html) | The numbers are the **same as yesterday** |
| [`errdump`](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/errDump_921.html) | No new `ERROR` or `CRITICAL` messages |

**A port that isn't `Online` can be fine.** `No_Module` means it's empty, and `No_Light` that nothing is connected or switched on. Compare with your list.

**Old errors don't matter, new ones do.** Every reboot of a server adds a few. See [what the counters mean](../troubleshooting/common-issues.md#port-is-down-or-has-errors).

## Every Month

- [ ] `sfpshow -health`: light, temperature and power of each optic, judged by MAPS
- [ ] `sensorshow`: fans, power supplies and temperature
- [ ] `hashow` on directors: `HA State synchronized`
- [ ] `license --show`: nothing ends soon
- [ ] `tsclockserver`: a time server, and not `LOCL`
- [ ] A new [backup](backup-restore.md) of each switch is on the server, and it isn't empty

## Before and After a Change

Save the same output **before** and **after**, then compare the two files:

```bash
for c in switchshow fabricshow islshow cfgactvshow porterrshow; do
  echo "=== $c"; ssh <user>@<switch> "$c"
done > <switch>_before.txt

# after the change, save it again as <switch>_after.txt
diff <switch>_before.txt <switch>_after.txt
```

Only your change, and the traffic numbers, should differ. Then check on **a server** that it has all its paths again.

## Verify

- You can explain every difference
- The error counters stay the same for 10 minutes
- Each server has all its paths, on both fabrics

## See also

- [Common Issues](../troubleshooting/common-issues.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
- [Scripts](scripts.md)
