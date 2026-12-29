---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "Fix common Cisco MDS problems: a host that cannot see storage, ports that are down or disabled, isolated links, zoning conflicts and congestion."
---
# Cisco MDS — Common Issues

<div class="kb-summary">
Fix common Cisco MDS problems: a host that can't see its storage, ports that are down, isolated links and congestion.

*Applies to: Cisco MDS 9000 · NX-OS 9.x*
</div>

```d2
direction: down
q1: "Is the host's port up?" {shape: diamond}
q2: "Are host and storage logged in?" {shape: diamond}
q3: "Are they in the same VSAN?" {shape: diamond}
q4: "Are they in the active zoning?" {shape: diamond}
port: "Check why the port is down"
login: "Check the adapter, cable and driver"
vsan: "Fix the VSAN through a change"
zone: "Fix the zoning through a change"
arr: "Check the array's host access"
q1 -> port: "No"
q1 -> q2: "Yes"
q2 -> login: "No"
q2 -> q3: "Yes"
q3 -> vsan: "No"
q3 -> q4: "Yes"
q4 -> zone: "No"
q4 -> arr: "Yes"
```

!!! note "What was checked"
    These facts come from published excerpts of Cisco's MDS 9000 guides for NX-OS 9.x. Nothing here was run on a real switch. `10` is an example VSAN and `fc1/4` is an example port, so use your own.

## Before you begin

- **Access:** a login that can only read is enough for the checks
- **Gather first:** when it started, what's affected, and what changed just before
- **Changes:** get approval before you change anything

!!! warning "Check the other fabric first"
    Before you turn off a port or change a VSAN or zoning, make sure every affected host has **working paths through the other fabric**. Otherwise you could cut off its storage.

## A Host Can't See Its Storage

Run these on the switch that the host is plugged into:

```bash
show interface brief
show flogi database vsan 10
show fcns database vsan 10
show zoneset active vsan 10
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

| Check | What it tells you |
|---|---|
| The port isn't up | A cable, SFP or port problem. See [A Port Is Down](#a-port-is-down) |
| The host isn't in `show flogi database` | It hasn't logged in. Check the adapter and driver |
| The storage isn't in `show fcns database` | It's not logged in, is in another VSAN, or a link between switches is down |
| Either one is missing from the active zoning | Zoning is blocking them |
| Everything is right | Check the array's host access and LUN mapping |

## A Port Is Down

```bash
show interface fc1/4
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The first line gives the reason:

| Reason | What to do |
|---|---|
| **Link failure or not connected** | Check the cable, both SFPs and the other device |
| **SFP not present** | Check that the SFP is pushed in and supported |
| **Inactive** | The port's VSAN was deleted or suspended. Check `show vsan` |
| **No port activation license available** | The port has no license |
| **Hardware failure** | Open a Cisco case |
| **Error disabled** | The switch turned it off to protect itself. **Find out why first** |

### Error Disabled

The text after "Error disabled" gives the cause. For example, **bit error rate too high** means a bad cable, SFP, patch panel or port, and **Duplicate SFP serial number** means that two SFPs share a serial number, often because they aren't genuine (from NX-OS 9.3(1)).

Fix the cause first. Then `shutdown` and `no shutdown` on that port turn it back on. **This interrupts the port**, so check that you have the right one. If the cause is still there, it'll turn off again.

## A Link Between Switches Is Isolated

"Isolated" means that the cable works, but the switches refuse to join.

| Reason | What's wrong |
|---|---|
| **Domain overlap** | Two switches have the same domain ID |
| **Zone merge failure** | The zoning is different on each side |
| **VSAN mismatch** | Each end is in a different VSAN |
| **ELP failure** or **ESC failure** | The switches couldn't agree on the link settings |
| **Domain manager disabled** | The domain feature is off for that VSAN |
| **VSAN not configured on peer** | The other switch doesn't have this VSAN |

```bash
show fcdomain domain-list vsan 10
show zone status vsan 10
show zoneset active vsan 10
show logging logfile | include MERGE
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Run them on **both** switches, and compare.

!!! danger "Don't guess which side to keep"
    - `zoneset import` and `zoneset export` **replace the active zoning on one of the switches**. If you choose the wrong direction, hosts lose their storage.
    - `fcdomain restart disruptive` stops traffic on **every switch in the VSAN**.

    Save the zoning from both switches, agree on which is right, and do it in a change window. See Cisco's guides for [zoning](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fabric/cisco-mds-9000-nx-os-fabric-configuration-guide-9x/configuring_and_managing_zones.html) and [domains](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/system-management/cisco-mds-9000-nx-os-system-management-configuration-guide-9x/configuring_domain_parameters.html).

For a merge failure, check the **mode** (basic or enhanced) and **default-zone** (permit or deny) in `show zone status` first. Both must match.

## A New Zone Doesn't Work

```bash
show zone status vsan 10
show zone pending-diff vsan 10
show zoneset active vsan 10
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- If the zone isn't in the active zoning, nobody activated it
- In enhanced mode, changes wait until someone runs `zone commit`. It applies **every** waiting change, including other people's, so read `show zone pending-diff` first

## Storage Is Slow

```bash
show interface fc1/4 counters
show interface fc1/4 txwait-history
show logging onboard txwait
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

**TxWait** is time that the port had data to send but had to wait. A high value on a host or array port points to a **slow device**. On a link between switches, the slow device is usually further along, so follow it to the last switch.

Also check for CRC errors and invalid transmission words, because damaged frames can look like congestion. If you need a case, see [Slowness](escalation.md#what-to-collect).

## A Setting Is Lost After a Restart

It wasn't saved. Check what you're about to save, because it includes everyone's changes:

```bash
show running-config diff
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Then run `copy running-config startup-config`.

## Verify resolution

- Every host has all its paths, in **both** fabrics
- `show interface fc1/4 counters` shows no new errors through a busy period
- The change is saved

## See also

- [Cisco MDS — Diagnostics](diagnostics.md)
- [Cisco MDS — Escalation](escalation.md)
- [Cisco MDS — Health Checks](../operations/health-checks.md)
