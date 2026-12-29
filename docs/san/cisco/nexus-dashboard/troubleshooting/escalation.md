---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "What to collect and what to leave alone before you open a Cisco support case for Nexus Dashboard."
---
# Cisco Nexus Dashboard — Escalation

<div class="kb-summary">
What to collect, and what to leave alone, before you open a Cisco case for Nexus Dashboard.

*Applies to: Cisco Nexus Dashboard 4.x*
</div>

```d2
direction: down
q1: "Have hosts lost storage?" {shape: diamond}
mds: "Open a case for the switches first"
a: "Stop other changes"
b: "Collect tech support"
c: "Check the file for secrets"
q2: "Is it severity 1 or 2?" {shape: diamond}
call: "Open the case, then phone"
web: "Open the case online"
q1 -> mds: "Yes"
q1 -> a: "No"
a -> b -> c -> q2
q2 -> call: "Yes"
q2 -> web: "No"
```

!!! note "What was checked"
    These facts come from published excerpts of Cisco's Nexus Dashboard 4.x guides. Nothing here was run on a real cluster. Version 3.x has different menus.

## Before you begin

- **Access:** a login that can only read is enough for the checks
- **Gather first:** when it started, what's affected, and what changed just before
- **Changes:** get approval before you change anything

## What to Collect

**Collect it before you restart anything.** Log in to each node as `rescue-user`:

```bash
acs version
acs health
acs show nodes
acs ntp show
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Then collect a [tech support file](diagnostics.md#collect-tech-support). Also note:

- The date and time of the problem. Cisco asks for this
- Whether the nodes are physical or virtual, and how many there are
- The date of your last good backup

If a switch is involved, collect its files too. See [Cisco MDS — Escalation](../../mds/troubleshooting/escalation.md#what-to-collect).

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

If you bought the cluster through another company, such as Dell or HPE, check your contract. You may need to call them instead.

## What to Write in the Case

```text
Problem:      <what is wrong, in one line>
Started:      <date, time and time zone>
Cluster:      <version, number and type of nodes>
Affected:     <number of hosts, and whether the other fabric works>
Changed:      <anything changed in the last 24 hours>
Tried so far: <each step and its result>
```

## What Not to Do

| Don't | Why |
|---|---|
| Run `acs reboot clean` or `factory-reset` | It erases the node |
| Restart a second node while one is down | You could stop the whole cluster |
| Restore a backup straight away | You could lose newer settings. Ask Cisco if it's the right fix |
| Change pods, containers or databases | You could lose data for good |
| Upgrade during the fault | You can't go back to the old version |

## Verify resolution

- Cisco agrees on the cause
- `acs health` is clean on every node
- Every switch can be reached, and new data arrives
- A new backup works, and the fix is in your change records

## See also

- [Nexus Dashboard — Common Issues](common-issues.md)
- [Nexus Dashboard — Diagnostics](diagnostics.md)
