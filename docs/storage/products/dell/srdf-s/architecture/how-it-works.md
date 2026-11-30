---
tags:
  - architecture
  - dell
description: "How SRDF/S protects writes, and what can change when a link fails."
---
# SRDF/S — How It Works

<div class="kb-summary">
How SRDF/S protects writes, and what can change when a link fails.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "The host writes to R1" {shape: rectangle}
s2: "R1 sends the data to R2" {shape: rectangle}
s3: "R2 receives and checks it" {shape: rectangle}
s4: "The host gets its confirmation" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

## How a Write Works

In synchronous mode, the array confirms a host's write only after the array with R2 says it
has **received and checked the data**. The links and R2's array can therefore affect how long
each write takes.

`Synchronized` means that R1 and R2 have the **same content**, with no invalid tracks. It
only describes that pair **at that time**. **Don't promise that no data could ever be
lost.** If replication is suspended while R1 is ready, new writes build up as invalid
tracks, and **R2 falls behind**.

## Pair States

| State | What Dell's guide says | Remember |
|---|---|---|
| `Synchronized` | Same content, with no invalid tracks | It can still include deleted or damaged data |
| `SyncInProg` | A sync is running, and there are invalid tracks | **R2 might not be consistent** |
| `Suspended` | The links are suspended. If R1 is ready, writes build up for R2 | **Don't resume it just because the link works** |
| `Split` | Both sides are ready to their hosts | **Both copies may have changed** |
| `Failed Over` | Operations have moved to R2 | Check that the old hosts **can't write** |
| `Partitioned` | The remote array can't be reached on that path, or there's a half or duplicate pair | It doesn't show **which copy is right** |
| `Invalid` | No other state applies. There could be a problem at the disk director level | Contact Dell Support |

`Consistent` is the normal state for **asynchronous** pairs. If you see it in an SRDF/S
group, check the mode. This table doesn't list every state.

## Consistency Groups

With SRDF/S consistency protection (**RDF-ECA**), the SRDF daemon watches for problems. If
**any R1 device** can't send its data, it stops data going to R2 for **the whole group**.
This keeps R2 consistent. Check that protection is on, the daemon works, and the group
includes **every device the app uses**.

Some consistency groups also depend on the SRDF daemon, **`storrdfd`**. Dell says:

- It's **off by default**, and must be turned on. The group must be created for SRDF
  consistency and **enabled** too.
- Each host that runs it must also run the base daemon, **`storapid`**.
- It runs on **each host where SRDF consistency is required**.
- Without Group Naming Services (GNS), you have to recreate an updated group on **each of
  those hosts**.

If a host is missed, it could have an **old list of devices**, so compare the group on every
host.

**Don't restart these daemons just to clear an error.** First, find out which groups and
hosts rely on them. Contact Dell Support if you aren't sure.

## When Links Fail

| Setting | What can happen |
|---|---|
| **Domino mode** | If host writes can't be sent, SRDF devices can become not ready to hosts. This can protect data, but **the app can stop** |
| **Autolink recovery** | It's off by default. If it's on and all links fail, the array can **restore the saved SRDF states by itself** when the links return |
| **Link limbo** | How long the array waits before updating a failed link's status. The default is 10 seconds. With **more than 10 seconds**, restarting SRDF in synchronous mode may make an app, database or host fail |

**Before you repair a link**, check these settings and protect R2. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

## Adaptive Copy Isn't Full Protection

Adaptive copy disk mode lets R1 move ahead of R2. Dell says it **can't fully protect against
data loss**, and doesn't guarantee a dependent-write consistent R2. Use it for the bulk of a
copy, then switch to synchronous mode with Dell's steps.

Above its **skew limit**, a device switches to synchronous mode. It goes back to adaptive
copy once it's below the limit. **Its mode right now doesn't show how it was protected
earlier.**

---

## See also

- [Srdf S — Design Standards](../design-standards/)
- [Srdf S — Integrations](../integrations/)
- [Srdf S — Deploy](../../deploy/)
