---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "When to call Dell about PowerPath, what to collect first, and what not to touch while you wait."
---
# PowerPath — Escalation

<div class="kb-summary">
When to call Dell Support, what to send, and what not to touch while you wait.

*Applies to: PowerPath*
</div>

```d2
direction: down
q: "Has an app lost its disk?" {shape: diamond}
n: "Call Dell and the incident lead NOW" {shape: hexagon}
l: "Is there only one path left?" {shape: diamond}
u: "Call today, as urgent"
o: "Collect the facts, open a case"
q -> n: "yes"
q -> l: "no"
l -> u: "yes"
l -> o: "no"
```

## Before you begin

- **Access:** use your own account, with `sudo` or Administrator rights only when you need them
- **Guide:** have Dell's PowerPath guide for your **exact** version and operating system
- **List:** have a trusted list of the devices and paths this server should have
- **Testing:** the commands match Dell's PowerPath guides, but **weren't run on a real system**. The older guides we checked cover Linux and versions 5.2 and 5.3, so check your own version

## How urgent is it?

| What's happening | What to do |
|---|---|
| Apps have lost their disks | **Phone Dell now**, at the highest level. Don't wait to collect files |
| Only one path is left, or paths keep failing | Phone Dell today |
| One path is dead, and the rest work | Open a case, and find the cause |
| A question or a planned upgrade | Check the release notes and E-Lab Navigator first |

Dell sets the final level. Your contract says how fast Dell must answer, so check it there.

## What to send

1. **What happened:** when it started, which servers and apps, and what users see
2. **What changed** in the day before, on the server, switch or array
3. **PowerPath output:** use the script in [Diagnostics](diagnostics.md#save-it-all-for-dell-support)
4. **Versions:** the system, kernel, adapter driver and firmware, and the array
5. **What you've tried**, with times

For example:

```text
Server: db-01 (example), Linux, 2 adapters, 2 fabrics
Started: 09:00 UTC. Last known good: 08:00 UTC
Changed: adapter firmware update at 08:00
Now: 8 disks, every path through adapter 2 is dead. Adapter 1 works
Effect: the database runs, but has no spare path
Tried: nothing changed yet
```

!!! danger "Check for secrets before you share anything"
    Logs and command output can contain passwords, keys, customer data and details about your systems. Check **all** of it, get approval, and use only Dell's official upload. If you find a secret, **don't send the file. Contact the security team.**

## Open the case

1. Sign in at Dell's support site (`https://www.dell.com/support`), or use the phone number in your contract.
2. Give the product, version and how urgent it is.
3. For an outage, **phone as well**. Don't rely on the web form.
4. Give the case number to the incident lead.

## Don't do this while you wait

| Don't | Why |
|---|---|
| Restart the server or PowerPath | The disks may not come back, and you lose evidence |
| Use the `restore`, `check` or `remove` commands without Dell | They can change or remove paths |
| Reset an adapter | It can cut paths that still work |
| Rescan or remove disks | It can hide the cause |
| Upgrade or switch to another multipath tool | It adds a second problem |

## If it's stuck

Ask for the duty manager. Say what the business has lost, and ask for the next step and a time. Ask the switch and array vendors to join the **same** call.

## Before you close the case

- Every disk and path matches your list, and every path is `alive`
- You know the cause, and what stops it from happening again
- The app owners have checked their data

## See also

- [Diagnostics](diagnostics.md)
- [Common issues](common-issues.md)
- [First response](../operations/common-issues.md)
