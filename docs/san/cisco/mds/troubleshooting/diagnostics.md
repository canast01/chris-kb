---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "Read-only Cisco MDS checks for hardware, ports, logins, zoning, domains and logs, with warnings for the commands that change something."
---
# Cisco MDS — Diagnostics

<div class="kb-summary">
Read-only checks for a Cisco MDS switch, with warnings for the commands that change something.

*Applies to: Cisco MDS 9000 · NX-OS 9.x*
</div>

```d2
direction: down
s: "Check the switch and its log"
q: "What's wrong?" {shape: diamond}
a: "Port errors: SFP and counters"
b: "Missing device: logins and zoning"
c: "Split fabric: domains and links"
d: "Slow: TxWait on every switch"
e: "Save the output with the time"
s -> q
q -> a
q -> b
q -> c
q -> d
a -> e
b -> e
c -> e
d -> e
```

!!! note "What was checked"
    These facts come from published excerpts of Cisco's MDS 9000 guides for NX-OS 9.x. Nothing here was run on a real switch. `10` is an example VSAN and `fc1/4` is an example port, so use your own.

## Before you begin

- **Access:** a login that can only read is enough for the checks
- **Gather first:** when it started, what's affected, and what changed just before
- **Changes:** get approval before you change anything

## The Switch

```bash
show version
show module
show environment
show system resources
show logging last 100
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Look for modules that aren't `ok` or `active`, failed fans or power supplies, and errors at the time the problem started.

## A Port

```bash
show interface fc1/4
show interface fc1/4 counters detailed
show interface fc1/4 transceiver details
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The totals are **since they were last cleared**, so one reading proves nothing. Save it, wait 10 minutes, and compare.

| What grows | What it points to |
|---|---|
| **Invalid CRCs** or **invalid transmission words** | A bad cable, SFP or patch panel, at either end. It doesn't say which part |
| **Link failures** or sync losses | The link is dropping |
| **TxWait** | The device or link can't take data fast enough |

Low receive power in the transceiver details points to the cable, or to the SFP at the **other** end.

!!! note "Clearing counters"
    `clear counters interface fc1/4` gives you a fresh start, but it erases evidence. Save the old values first, and ask Cisco if you have an open case.

## Old Events

Each module keeps its own log, and it survives a restart:

```bash
show logging onboard error-stats
show logging onboard txwait
show accounting log
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`show accounting log` lists the commands that people ran, and when.

## Logins and Zoning

```bash
show flogi database
show fcns database detail vsan 10
show zone member pwwn <wwpn> vsan 10
show zone analysis active vsan 10
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- `show flogi database` lists devices on **this switch only**. `show fcns database` lists the whole VSAN
- `show zone analysis active` shows who last activated the zoning, and when. **Unresolved** members are often devices that are off or mistyped

## Domains and Links

```bash
show fcdomain domain-list vsan 10
show topology
show port-channel summary
show interface trunk vsan 10
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Every switch in the VSAN should have its own domain ID, and there should be one **Principal**.

## Hardware Tests

```bash
show diagnostic result module 1 all
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

This shows past results. Starting new tests with `diagnostic start` is different, because some tests can affect traffic. **Ask Cisco first.**

## Debug Commands

`debug` can overload a busy switch. Don't use it in production unless Cisco asks. If it's already on, `undebug all` turns it off.

## Verify resolution

- The error counters have stopped growing
- `show logging last 100` has no new errors
- Every host has all its paths

## See also

- [Cisco MDS — Common Issues](common-issues.md)
- [Cisco MDS — Escalation](escalation.md)
- [Cisco MDS — Health Checks](../operations/health-checks.md)
