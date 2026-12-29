---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "Read-only Brocade Fabric OS checks for switch health, ports, links between switches, zoning and logs, in the order to run them."
---
# Brocade Fabric OS — Diagnostics

<div class="kb-summary">
Checks for switch health, ports, links between switches, zoning and logs, in the order to run them.

*Applies to: Brocade Fabric OS 9.x*
</div>

```d2
direction: down
h: "1. Switch health"
p: "2. The port"
f: "3. The fabric"
z: "4. Zoning"
l: "5. Logs"
q: "Do you know the cause?" {shape: diamond}
fix: "Fix it through a change"
sup: "Collect support files, then call"
h -> p -> f -> z -> l -> q
q -> fix: "Yes"
q -> sup: "No"
```

!!! note "What was checked"
    Commands were checked against Broadcom's Fabric OS 9.2.x command reference. Nothing here was run on a real switch. Command names and options can differ in other versions, so check yours with `help <command>`. On a director, `<port>` means slot and port, such as `3/12`.

## Before you begin

- **Access:** a switch login that can only read is enough for the checks
- **Gather first:** the time it started, the switch and port, and what changed just before
- **Changes:** get approval before you change a port or zoning

## Step 1: Switch Health

```bash
mapsdb --show
sensorshow
firmwareshow
license --show
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

MAPS is the part of Fabric OS that watches health. Each area shows one of these:

| State | Meaning |
|---|---|
| **No Error** | Nothing found |
| **In operating range** | There were errors, but they're within your limits |
| **Out of operating range** | A limit was passed. Read the rule that it names |

## Step 2: The Port

```bash
portshow <port>
portcfgshow <port>
sfpshow <port>
portstatsshow <port>
porterrshow
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Write down the counters before you clear anything. `portstatsclear` **wipes the evidence**, and support may need it. For what the counters mean, see [Port Is Down or Has Errors](common-issues.md#port-is-down-or-has-errors).

Light levels depend on the SFP model. Use that model's limits, not a general number.

!!! warning "Link and loopback tests stop traffic"
    A D_Port test (`portcfgdport`, then `portdporttest`) checks the cable and SFPs between two switches, but **the port can't carry data during the test**. `portloopbacktest` and `spinfab` are also tests, not checks. Use them only in a maintenance window, with help from support.

## Step 3: The Fabric

```bash
fabricshow
islshow
trunkshow
topologyshow
urouteshow
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Check that every switch is listed, and that each link has the speed you expect.

| To find | Use |
|---|---|
| A device anywhere in the fabric | `nodefind <wwn>` |
| Devices on this switch | `nsshow` |
| Buffers on long links | `portbuffershow` |
| Congestion and slow devices | `mapsdb --show congestion` |

## Step 4: Zoning

```bash
cfgactvshow
cfgshow
cfgtransshow
defzone --show
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`cfgactvshow` is the zoning **in use now**. `cfgshow` also lists what's saved. If they differ, find out why before you change anything.

## Step 5: Logs

| Log | Command |
|---|---|
| Events, one page at a time | `errshow` |
| Events, all at once | `errdump` |
| Who changed what | `auditdump --show` |
| Port events | `portlogshow <port>` |

On a director with two control processors (CPs), `errshow` and `auditdump` show **only the CP you're on**. Check both.

## Step 6: Support Files

```bash
supportsave
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

It asks where to send the files, and it can take several minutes. Don't put the password in the command. **Run it before you restart anything.** See [Escalation](escalation.md).

!!! danger "Check for secrets before you share anything"
    Logs and support files can contain passwords, keys, customer data and details about your systems. Get approval, and use only Broadcom's or your switch vendor's official upload. If you find a secret, **don't send the file. Contact the security team.**

## Verify resolution

- `mapsdb --show` has no new rules out of range
- The port's error counters stay the same
- Every host has all its paths

## See also

- [Fabric OS — Common Issues](common-issues.md)
- [Fabric OS — Escalation](escalation.md)
- [Fabric OS — Health Checks](../operations/health-checks.md)
