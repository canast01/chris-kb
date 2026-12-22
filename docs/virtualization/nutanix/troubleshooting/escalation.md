---
tags:
  - nutanix
  - troubleshooting
  - support
description: "Open a Nutanix support case: when to call at once, how priorities work, what to prepare, how to give remote access, and what not to do while you wait."
---
# Nutanix — Escalation

<div class="kb-summary">
When to call Nutanix Support, which priority to choose, and what to have ready.

*Applies to: AOS 7.x*
</div>

---

## Before you begin

Prepare this **before** you need it:

- [ ] An account on `portal.nutanix.com` for everyone who may open a case, connected to your company
- [ ] The serial numbers of all nodes, stored outside the cluster
- [ ] The support phone number for your country
- [ ] A valid support contract

---

## Call at once

- VMs are down, or can't reach their data.
- Two nodes, or disks in two nodes, have failed.
- The cluster is read-only, or close to 95% full.
- A second CVM goes down while the first one is still down.
- An upgrade stopped and the cluster isn't healthy.
- You see signs of data loss.

For these, open the case on the portal **and call**. Don't first try everything else.

---

## Priorities

| Priority | When | First answer, Production | First answer, Mission Critical |
|---|---|---|---|
| **P1** | The system is down, or data isn't available or at risk | 1 hour | 30 minutes |
| **P2** | It works, but with serious limits | 4 hours | 2 hours |
| **P3** | A problem with little effect | 8 hours | 4 hours |
| **P4** | A question or request | Next two business days | Next two business days |

These are targets for the first answer, not for the solution. See [the support guide](https://www.nutanix.com/support-services/product-support) for the current terms.

```d2
direction: down

a: "Are VMs down, or is\ndata at risk?" {shape: diamond}
b: "Is work seriously\nlimited?" {shape: diamond}
c: "Is something\nbroken?" {shape: diamond}
p1: "P1: portal and phone"
p2: "P2"
p3: "P3"
p4: "P4"

a -> p1: "yes"
a -> b: "no"
b -> p2: "yes"
b -> c: "no"
c -> p3: "yes"
c -> p4: "no"
```

---

## What to collect

For a P1, open the case first and collect while you wait.

```bash
# Versions and names
ncli cluster info

# Health
cluster status
ncli cluster get-domain-fault-tolerance-status type=node
ncc health_checks run_all

# Logs around the problem
logbay collect --duration=-4h
```

[Diagnostics](../diagnostics/) has more ways to collect logs.

**Write a short description:**

```text
What doesn't work:
Since when (date, time, time zone):
Who is affected, how many VMs:
What changed before it:
What we've tried, and the result:
Cluster name, AOS, AHV and Prism Central version:
Serial number of the node:
Contact person and phone number:
```

---

## Give remote access

Support can work on the cluster through a tunnel that **you** open and close.

- In Prism Element: **Settings → Remote Support → Enable for**, and choose a time.
- Or on a CVM, for two hours:

```bash
ncli cluster start-remote-support duration=120
ncli cluster get-remote-support-status
```

Close it when the work is done:

```bash
ncli cluster stop-remote-support
```

The CVMs need outgoing access for this. See [Ports](../../architecture/ports/). If your rules don't allow a tunnel, use a screen-sharing session instead.

**Pulse** is something else. It only sends health data to Nutanix, and doesn't give anyone access.

---

## While you wait

- Don't restart CVMs, hosts or services.
- Don't remove nodes or disks.
- Don't upgrade.
- Don't delete logs.
- Keep a list of everything you do, with times.

---

## If it doesn't move

1. Ask in the case for the next step and a time.
2. If the effect has grown, ask for a higher priority, and explain why.
3. Ask for the support manager on duty.
4. Tell your Nutanix account team.

---

## Verify resolution

Before you agree to close the case:

- [ ] Data Resiliency is **OK**, and NCC has no new problems
- [ ] The cause is written in the case, not only the fix
- [ ] The remote support tunnel is closed
- [ ] Temporary accounts, keys and firewall rules are removed
- [ ] You know how to notice this problem earlier next time

---

## Sources

- [Nutanix product support](https://www.nutanix.com/support-services/product-support)
- [Command reference for AOS 7.3](https://portal.nutanix.com/page/documents/details?targetId=Command-Ref-AOS-v7_3)

## See also

- [Nutanix — Common Issues](../common-issues/)
- [Nutanix — Diagnostics](../diagnostics/)
