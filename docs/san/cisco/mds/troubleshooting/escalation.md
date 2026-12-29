---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "What to collect and what to leave alone before you open a Cisco support case for an MDS switch or fabric."
---
# Cisco MDS — Escalation

<div class="kb-summary">
What to collect, and what to leave alone, before you open a Cisco case for an MDS switch.

*Applies to: Cisco MDS 9000 · NX-OS 9.x*
</div>

```d2
direction: down
a: "Stop other changes on the fabric"
q1: "Is it slowness?" {shape: diamond}
s: "Slowdrain file from every switch"
t: "tac-pac on each switch involved"
c: "Check the files for secrets"
q2: "Is it severity 1 or 2?" {shape: diamond}
call: "Open the case, then phone"
web: "Open the case online"
a -> q1
q1 -> s: "Yes"
q1 -> t: "No"
s -> c
t -> c
c -> q2
q2 -> call: "Yes"
q2 -> web: "No"
```

!!! note "What was checked"
    These facts come from published excerpts of Cisco's MDS 9000 guides for NX-OS 9.x. Nothing here was run on a real switch. `10` is an example VSAN and `fc1/4` is an example port, so use your own.

## Before you begin

- **Access:** a login that can only read is enough for the checks
- **Gather first:** when it started, what's affected, and what changed just before
- **Changes:** get approval before you change anything

## What to Collect

**Collect it before you restart anything.**

```bash
show version
show inventory
show interface brief
show logging last 200
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`show inventory` has the serial number that Cisco needs.

| Problem | What to run |
|---|---|
| **Most problems** | `tac-pac`, on every switch involved |
| **Slowness** | `show tech-support slowdrain`, on **every switch in the fabric at about the same time** |
| **One module or port** | Also `show tech-support module <number>` |

From NX-OS 8.4(2d) and 9.2(1), `tac-pac` puts the full details and the onboard log in one file. It takes several minutes, then shows the file name. If the name starts with `volatile:`, **a restart deletes it**, so copy it off the switch straight away, with SCP or SFTP. On older versions, use `show tech-support details` and `show logging onboard`.

!!! danger "Check for secrets before you share anything"
    Support files can contain passwords, keys, customer data and details about your systems. Get approval, and only upload them to your case in Cisco's Support Case Manager. If you find a secret, **don't send the file. Contact the security team.**

## Open the Case

Use Cisco's [Support Case Manager](https://mycase.cloudapps.cisco.com/case). You need a Cisco.com login, a contract number and a serial number.

| Severity | Cisco's meaning |
|---|---|
| **1** | Critical impact on your business. The product is down |
| **2** | Substantial impact. The product is degraded |
| **3** | Minimal impact. The product is partly degraded |
| **4** | No impact. You have a question |

**For severity 1 or 2, phone as well.** In the US and Canada, call **1 800 553 2447**. For other countries, see [Cisco's list](https://www.cisco.com/c/en/us/support/web/tsd-cisco-worldwide-contacts.html). Your contract says how fast they must answer.

If you bought the switch through another company, such as Dell or HPE, check your contract. You may need to call them instead.

## What to Write in the Case

```text
Problem:      <what is wrong, in one line>
Started:      <date, time and time zone>
Switches:     <names, models, serial numbers, NX-OS versions>
Affected:     <number of hosts, and whether the other fabric works>
Changed:      <anything changed in the last 24 hours>
Tried so far: <each step and its result>
```

## What Not to Do

| Don't | Why |
|---|---|
| Restart a switch or module to see if it helps | It interrupts traffic, and evidence can be lost |
| Clear the counters or logs | Cisco needs them |
| Change zoning or restart a domain | It can cut hosts off from storage |
| Upgrade NX-OS during the fault | It adds a second change to investigate |
| Swap several parts at once | You won't know which one was bad |

## Verify resolution

- Cisco agrees on the cause
- Every host has all its paths
- The counters stay the same through a busy period
- The fix is written in your change records

## See also

- [Cisco MDS — Common Issues](common-issues.md)
- [Cisco MDS — Diagnostics](diagnostics.md)
