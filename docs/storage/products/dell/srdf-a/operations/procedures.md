---
tags:
  - dell
  - operations
description: "How to plan SRDF/A changes, failover, failback and resync without overwriting the right copy."
---
# SRDF/A — Procedures

<div class="kb-summary">
How to plan SRDF/A changes, failover, failback and resync without overwriting the right copy.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Check both arrays" {shape: rectangle}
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

## Before Any SRDF Change

!!! danger "Check automatic link recovery before you repair a link"
    If **autolink recovery** is on and all the links failed, the array can **restore its
    saved SRDF states by itself** when they return. It's off by default, but **check it, and
    protect every copy, before the repair**. If you can't check it, ask Dell how to repair
    the link safely. SRDF/A also has separate **auto-recovery** and **autostart** settings,
    so check those too. Auto-recovery is on by default in supported versions.

!!! danger "The wrong action can overwrite your newest data"
    **After a failover, R2 may have the newest data.** A device called R1 may not have the
    right data, and the names can change after a swap. Never run several actions together,
    and don't use `-force` or `-symforce` to clear an error. **Don't use `-noprompt`.** It
    skips a final check.

This shows what some actions do in Dell's **Solutions Enabler 10.4 SRDF CLI guide (April
2026)**. Other versions, SRDF/Metro, Star, Smart DR, cascaded and concurrent setups can work
differently.

| Action | What it does |
|---|---|
| **Full establish** | Marks **all of R2** as out of date, then copies **R1 over R2** |
| **Full restore** | Copies **R2 over R1** |
| **Failback** | Stops host writes to R2, copies R2's changes to R1, then allows writes to R1 |
| **Update** | Copies R2's changes to R1 while hosts can still write to R2 |
| **Failover** | Allows writes to R2. It only blocks R1 **if R1 is working**, so it might not block it in a disaster |
| **Split** | Stops copying and allows writes to R2. **Both sides can then change** |

With the force option, **failback and update can also overwrite changes made on R1**. Other
actions have their own risks, so check each one in the guide.

1. For a real outage, tell the incident lead and contact Dell Support **now**. **Losing
   contact with a site doesn't prove its hosts have stopped writing.**
2. Save the results from **both arrays**, if you can reach them. Record the array IDs, RDF
   groups, devices, roles, states, invalid tracks and times. **If you can't check one side,
   its state is unknown.**
3. Check which hosts can write to each copy. Ask the app owners **which copy has the right
   data**, and how much data loss they accept.
4. **Block writes to the other copy in a way you can check.** Don't rely only on an SRDF
   action to block a site you can't reach.
5. **Before any resync, protect a consistent copy of R2** using a method Dell supports. R2
   might not be consistent until the resync finishes. Also protect the right copy, and any
   snapshots or separate backups. Stop automatic jobs that
   could delete, expire or overwrite them. Check this with Dell Support first.
6. Use the guide for your **exact version and SRDF setup**. Write down the source, target
   and copy direction for **every device pair**. Have a second person check them.
7. Get approval for **one action**. Check its result on both arrays before you choose the
   next. **If anything is unexpected, stop.** Don't retry, force or reverse it.
8. Have the app owners check their data before users return. Don't start replication again
   until the **copy direction** has been checked again.

If SRDF commands from an old page have been run, **don't run anything else to undo them**.
Save the results, protect every copy, and contact Dell Support.

---

## Plan a Suspend or Resume

Suspending replication leaves R2 further behind. By default, Dell says a suspend waits for
the current cycle, which **can take a long time**. It fails if a device is in domino mode.

1. Find out whether you **really need** to suspend it. Check every app, pair and recovery
   target.
2. Agree how long it can be suspended, and what happens if R1 fails during that time.
3. Follow the safety steps and Dell's guide. **Don't use `-immediate` just because it's
   taking a long time.**
4. Before you resume, check both arrays, host writes, invalid tracks and the copy direction.
   **Protect a consistent R2 copy before any resync.**
5. Afterwards, check **every pair**, the links, the age of R2 and the app.

---

## Plan a Failover

!!! danger "Failover might not block R1 in a disaster"
    Failover only blocks writes to R1 **if R1 is working**. **If you can't reach that site,
    its hosts could still be writing.** Block them in a way you can check.

1. Follow **every** safety step. Include **everything the app uses**, not just some of its
   devices.
2. **Planned:** stop the app and check that it's stopped. Use Dell's steps for your setup to
   get the latest data to R2. **Don't assume that all of it has arrived.**
3. **Unplanned:** contact Dell Support. Check the age of R2's data, and get the owner's
   approval for any loss.
4. Get approval for **one action** in Dell's guide. Don't skip prompts, or use `-force` or
   `-immediate` to clear an error.
5. Check that hosts **can't write to the old copy**. Match each disk's WWN and size, and
   check every path. **Never write to a disk to test it.**
6. Have the app owners check their data before users return. Protect the new data before
   you plan failback.

---

## Plan a Failback or Resync

!!! danger "After a failover, R2 may have the newest data"
    Copying the **wrong way** can destroy it. **Don't run a restore and then an establish as
    one set of steps.** R2 also might not be consistent until a resync finishes.

1. Compare the data and changes on **both sides**. If both have changed, stop and ask the
   app owners and Dell Support what to keep.
2. **Protect a consistent R2 copy**, then follow the [backup
   checks](backup-restore.md#protect-r2-before-a-resync).
3. Write down the source, target and copy direction for **every pair**. Have a second person
   check them, because roles can change.
4. Stop the app, and block writes as Dell's guide says. Get approval for **one action**.
5. Check every pair and invalid tracks on **both sides**. Check the app's data before you
   choose the next step. **If it isn't what you expected, stop.**
6. Don't restart normal replication until the direction has been **checked again**. Keep the
   protected copy until the resync is complete and the app has been checked.

---

## Add or Remove Pairs

This can affect data, consistency and an active SRDF/A session. A new pair's first copy can
**erase its target**.

1. Check every source, target, size, WWN, host and owner. **Prove that the target has no
   data you need.**
2. Check the app's consistency, space, links and cache.
3. Use Dell's steps for an **active SRDF/A session** and your exact setup. Don't use
   `addpair` from old pages. It isn't in Dell's 10.4 guide.
4. Get approval for one step, then check **every pair in the group**, not just the new ones.

---

## Respond to a Problem

1. Tell the incident lead and contact Dell Support. Check whether apps can still work.
2. Save the results from **both arrays**, if you can reach them. Record recent changes and
   host access.
3. Protect every copy. Stop jobs that could change replication or delete recovery copies,
   and check this with Dell Support first.
4. **Don't resume, resync, split, swap, fail over or fail back to see if it helps.** Use the
   [common issues](../troubleshooting/common-issues.md) and [escalation
   steps](../troubleshooting/escalation.md).

---

## See also

- [Srdf A — Health Checks](../health-checks/)
- [Srdf A — CLI Reference](../cli-reference/)
- [Srdf A — Common Issues](../../troubleshooting/common-issues/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- Invalid tracks were checked on **both sides**
- The app owners have checked their data
