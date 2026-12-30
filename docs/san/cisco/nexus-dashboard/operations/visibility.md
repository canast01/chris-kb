---
tags:
  - san
  - operations
description: "Find a host, its storage, zones and path in Nexus Dashboard, and see who changed what."
---
# Cisco Nexus Dashboard — Visibility

<div class="kb-summary">
How to find a host or storage port, follow its path, and see who changed something.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: right
h: "Host port\n(WWN)"
s1: "Switch\nand port"
z: "Active\nzone"
s2: "Switch\nand port"
t: "Storage\nport"
h -> s1 -> z -> s2 -> t
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** an Observer can look
- **Changes:** nothing here changes a setting, unless a step says so
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

## Find a Host

You need its **WWN**, the address of its Fibre Channel port. It looks like `10:00:00:00:c9:12:34:56`. Get it from the host, not from an old list.

1. Search for the WWN or the device alias in the fabric
2. Note the switch, port and VSAN
3. Do the same in the **other fabric**. A host should be in both

On the switch:

```bash
show flogi database
show fcns database
show device-alias database
```

If the WWN isn't in `show flogi database`, the host isn't connected to that switch. Check the cable, the port and the host. Zoning isn't the problem yet.

## Check the Zone

**Analyze > Active Zones** shows what works now. **Manage > Zoning** also shows zones that aren't active.

On the switch:

```bash
show zoneset active vsan <number>
```

A star (`*`) in front of a member means that it's online.

## Follow the Path

The **topology** view shows the switches and links between a host and its storage. With performance data turned on, you see how busy each link is.

## See Who Changed What

**Admin > History and Logs** shows the time, user, object and action. It's on by default. It only knows about changes made **through Nexus Dashboard**. For changes made directly on a switch:

```bash
show accounting log
```

More: [History and logs](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/reviewing-history-and-logs.html).

## LAN Fabrics

Tools such as traffic analytics and flow telemetry are for LAN and ACI fabrics, not for Fibre Channel. Turn traffic analytics on for the cluster first, then for each fabric. See [Analyzing your network](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/analyzing-and-troubleshooting-your-network.html).

## Verify

- You found the host in fabric A **and** B
- Both the host and the storage have a star in the active zone

## See also

- [Fabric Health](fabric-health.md)
- [Procedures](procedures.md)
- [Cisco MDS — Common Issues](../../mds/troubleshooting/common-issues.md)
