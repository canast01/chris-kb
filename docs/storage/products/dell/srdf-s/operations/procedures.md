---
tags:
  - dell
  - operations
description: "How to plan SRDF/S link repairs, mode changes, failover and resync safely."
---
# SRDF/S — Procedures

<div class="kb-summary">
How to plan SRDF/S link repairs, mode changes, failover and resync safely.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Check both arrays and automatic settings" {shape: rectangle}
s2: "Find and protect the right copy" {shape: rectangle}
s3: "Block writes to the other copy" {shape: rectangle}
s4: "Check the direction for every pair" {shape: rectangle}
s5: "Get approval for one action" {shape: rectangle}
s6: "Check the result before the next action" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
s5 -> s6
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

!!! danger "Use the safety steps before any change"
    Start with the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change). Find and protect the right copy, block writes to the other one, and
    check the copy direction for **every pair**. There are **no commands for changes here**.

---

## Repair a Link

Copying might start **automatically** when the links return. That could leave R2 inconsistent
before anyone has checked it.

1. Tell the incident lead, app owners and Dell Support. Check which apps have stopped.
2. Check both arrays, if you can. Check **autolink recovery, domino mode and link limbo**. If
   you can't check a setting, treat it as **unknown**, and ask Dell how to repair the link
   safely.
3. Find out which copy is right, and whether **both sides have changed**. Block writes
   safely.
4. Protect a **consistent R2 copy** and the other copies you need.
5. Agree the repair with the network team and Dell. Decide how you'll control or stop any
   automatic action **before the links return**.
6. Repair one path at a time, if Dell's plan allows it. Watch **both arrays**. Get approval
   before the next step.
7. Check every pair, its mode, consistency protection, the app and its speed.

---

## Change the Replication Mode

Changing from synchronous mode can leave **R2 behind R1**. Going back can slow down the app.

1. Find out why the change is needed. **Don't use it as a quick fix for a slow app or link.**
2. Agree with the app owners how much data could be lost. Protect R2 and a separate backup.
3. Check the rules for every pair, group and **TimeFinder session**. Some can stop a change
   to async. If you plan to go back to SRDF/S, check **link limbo**. Dell warns against more
   than 10 seconds when SRDF restarts in synchronous mode.
4. Get approval for one step in Dell's guide, then watch the app and both arrays.
5. Before you call it SRDF/S again, check that **every pair** is in synchronous mode and
   `Synchronized`. Also check its consistency protection.

---

## Plan a Suspend or Resume

If replication is suspended while R1 is ready, new writes build up as invalid tracks, and
**R2 falls behind**. Dell says a suspend fails if a device is in domino mode. **Don't force
it.**

1. Check whether you really need to suspend it. Agree how long for, and what happens if R1
   fails.
2. Follow the safety steps and Dell's guide.
3. Before you resume, check both arrays, host writes, the copy direction and invalid tracks.
   **Protect a consistent R2 copy.**
4. Afterwards, check every pair, its mode and the app.

---

## Plan a Failover

Failover only blocks writes to R1 **if its array is working**. If you can't reach that site,
**its hosts could still be writing**.

1. Follow **every** safety step, for **everything the app uses**.
2. **Planned:** stop the app and check that it has stopped. Check that every pair is in
   synchronous mode and `Synchronized` on both arrays. **Unplanned:** contact Dell Support,
   and don't assume that R2 has the newest data.
3. Block the old hosts **in a way you can check**.
4. Get approval for one action in Dell's guide. Don't skip prompts or use force to clear an
   error.
5. Match each disk's WWN and size, and check every path. **Don't write to a disk to test
   it.**
6. Have the app owners check their data before users return.

---

## Plan a Failback or Resync

After a failover, R2 may have the **newest data**. Copying the wrong way can destroy it.

1. Compare **both sides**. If both have changed, stop and ask the app owners and Dell Support
   what to keep.
2. Protect a consistent R2 copy and the other copies you need. R2 **might not be consistent
   until a resync finishes**.
3. Write down the source, target and copy direction for every pair. Have a second person
   check them.
4. Block writes as Dell's guide says, then get approval for **one action**. Don't run a
   restore and an establish together.
5. Check every pair and the app before you choose the next step.

---

## Add or Remove Pairs

A new pair's first copy can **erase its target**. Removing a pair **stops protecting its
data**.

1. Check every array, device, size, WWN, host and owner. For a new pair, **prove that its
   target has no data you need**.
2. Get the app owners' approval, and protect any data you need.
3. Follow Dell's steps for your group and mode. Afterwards, check consistency protection for
   **the whole app**.

---

## Respond to a Problem

Tell the incident lead and contact Dell Support. Protect every copy and save results from
both arrays. **Don't change replication, or repair a link, until you've checked what might
happen automatically.** If there's an immediate danger, follow your emergency plan. Then use
the [common issues](../troubleshooting/common-issues.md).

---

## See also

- [Srdf S — Health Checks](../health-checks/)
- [Srdf S — CLI Reference](../cli-reference/)
- [Srdf S — Common Issues](../../troubleshooting/common-issues/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
