---
tags:
  - troubleshooting
  - fibre-channel
  - san
  - networking
  - known-issues
description: "Common Fibre Channel problems with cause and solution: ports that don't come up, zones, joined switches, missing paths and slow storage."
---
# Fibre Channel — Known Issues

<div class="kb-summary">
Common Fibre Channel problems, each with its cause and solution. For an unknown cause, start with [FC Troubleshooting](index.md).

*Applies to: Brocade Fabric OS and Cisco MDS NX-OS*
</div>

```d2
direction: right

l: "Link\noptic, cable, speed"
f: "Fabric\nlogin, zone, ISL"
s: "Storage\nhost, volume"
h: "Server\ndriver, multipath"

l -> f -> s -> h: "check in this order"
```

## Before you begin

- Check that the server still has working paths in the other fabric.
- Save the active zones and the error counters before you change something.

---

## Link and login

| Problem | Cause | Solution |
|---|---|---|
| Port stays down | Dirty or bad optic, wrong cable, speeds that don't match | Check the light level with `sfpshow` or `show interface transceiver`. Set the same speed on both ends |
| Port is disabled after errors | The switch protected the fabric | Read the reason in the log and fix it **before** you enable the port |
| Port is online, but in the wrong VSAN | Cisco: the port belongs to VSAN 1 | Put it into the right VSAN |
| Server logs in and out | Restarting server, bad optic, HBA firmware | Compare the times with the server's log |

---

## Zones

| Problem | Cause | Solution |
|---|---|---|
| New server sees nothing | The zone was saved but not activated | `cfgenable`, or `zoneset activate` and, in enhanced mode, `zone commit` |
| A server lost storage after a zone change | An old configuration was activated | Activate the right one again. Then find out who used which name |
| A new HBA sees nothing | The zone and storage still have the old WWPN | Change it in both places |
| Two switches stay separate | Different zones, or the same domain ID twice | Compare zones and IDs before you join them |

---

## Paths and speed

| Problem | Cause | Solution |
|---|---|---|
| Only half of the paths | One fabric has no zone or cable | Check that fabric only |
| Everything works until a controller restarts | Paths go to one controller only | Zone each server port to **both** controllers |
| All servers are slow, no errors | One slow device blocks the fabric | [Find it](index.md#slow-but-no-errors) |
| Slow after an update | Path policy was changed, or data takes the longer way | Check the [policy](../paths/index.md#path-policy) and which paths are optimized |

## See also

- [FC Troubleshooting](index.md)
- [Zoning](../zoning/index.md)
