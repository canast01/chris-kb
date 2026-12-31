---
tags:
  - certification
  - san
description: "Zoning explained: zones, the active zone set, the default zone, and the commands for Brocade and Cisco MDS."
---
# SAN Zoning

<div class="kb-summary">
Zoning decides which server ports can see which storage ports.

*Applies to: Fibre Channel in general, Brocade Fabric OS and Cisco MDS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Alias\n(a name for a WWPN)"
z: "Zone\n(who sees whom)"
c: "Zone set or config\n(many zones)"
x: "ACTIVE zone set\n(this one counts)"
a -> z -> c
c -> x: "activate"
```

**A change does nothing until you activate it.** This is the most common trap, at work and in exams.

## One server port per zone

- Put **one** server port in each zone, with the storage ports that it needs
- Then a faulty server disturbs no other server
- Zone by **WWPN**, with aliases that people can read
- Do the same in the second fabric, with the other port of the server

| Zone by | Good | Bad |
|---|---|---|
| WWPN | You can move the cable | A new card needs a zoning change |
| Switch port | A new card just works | Whoever uses that port gets the access |

Don't mix both kinds in one zone.

## Hard or soft?

- **Hard:** the switch hardware drops frames that aren't allowed. Modern switches do this, also for zones with WWPNs
- **Soft:** the name server only *hides* the other port

Exams like this difference. It has **nothing** to do with zoning by WWPN or by port.

## When no zone set is active

Then the **default zone** decides. Many notes say "everybody sees everybody", but that's only half true:

| Default zone | Without an active zone set |
|---|---|
| Access allowed | Every device can see every other one |
| No access | **Nobody sees anything. All servers lose their disks** |

Cisco MDS denies by default. On Brocade, look first: `defzone --show`.

!!! danger "Never turn zoning off to test something"
    Both results are bad: an open SAN, or an outage.

## Commands

**Brocade**

```bash
defzone --show
cfgactvshow                                     # what is active now
alicreate "srv01_p1","10:00:00:00:00:00:00:01"
zonecreate "z_srv01_p1_array1","srv01_p1;array1_a"
cfgadd "cfg_prod","z_srv01_p1_array1"
cfgsave
cfgenable "cfg_prod"                            # asks before it activates
```

**Cisco MDS**

```text
show zone status vsan 10
show zoneset active vsan 10
configure terminal
zone name z_srv01_p1_array1 vsan 10
  member pwwn 10:00:00:00:00:00:00:01
  member pwwn 50:00:00:00:00:00:00:01
zoneset name zs_prod vsan 10
  member z_srv01_p1_array1
zoneset activate name zs_prod vsan 10
zone commit vsan 10                             # only in enhanced mode
```

The numbers and names are examples. **Use the name of the zone set that's active now.** Activating another one replaces *all* zones.

## VSAN and Virtual Fabric

Both split one switch into several separate fabrics, each with its own zoning. To share a device between fabrics without joining them, Cisco has **Inter-VSAN Routing**, and Brocade has **Integrated Routing** with LSAN zones.

## Check yourself

- [ ] I can say what happens if I only save, and don't activate
- [ ] I know what the default zone does in both settings
- [ ] I can write the commands for one new server, for both vendors

At work, follow the full steps for [Brocade](../../../san/brocade/fabric-os/operations/procedures.md) or [Cisco MDS](../../../san/cisco/mds/operations/procedures.md).
