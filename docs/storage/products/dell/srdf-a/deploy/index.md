---
tags:
  - dell
  - deployment
search:
  boost: 1.5
description: "How to plan and set up SRDF/A without copying data in the wrong direction."
---
# SRDF/A — Initial Deployment

<div class="kb-summary">
How to plan and set up SRDF/A without copying data in the wrong direction.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Check every device pair" {shape: rectangle}
s2: "Prove that R2 has no data you need" {shape: rectangle}
s3: "Check the source and target" {shape: rectangle}
s4: "Get approval for the first copy" {shape: rectangle}
s5: "Check every pair and the app" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: Dell PowerMax SRDF/MetroDR Demonstration](https://www.youtube.com/watch?v=IcyYmlOB0xg){ .md-button }
<!-- /video-link -->

The video is extra help and **may cover a different SRDF setup**. Follow Dell's guide for
your exact setup.

!!! danger "The first copy can erase the data on its target"
    For a normal full establish, **R1 is copied over R2**. Before you start, prove that R2
    has no data you need. There are **no setup commands to copy here**. Follow Dell's guide
    and the [SRDF safety steps](../operations/procedures.md#before-any-srdf-change).

## 1. Plan

1. Check that the arrays, versions, licenses, devices and SRDF setup are supported
   **together**.
2. Check the link, cache, DSE pool and R2 storage for busy times, outages and growth.
3. List **every device pair**. Check each source, target, size, WWN, host and owner.
4. Plan for consistency, alerts, a protected R2 copy, separate backups and how to block a
   site.

## 2. Check That R2 Is Empty

1. Have the target owner and a second person check **every R2 device**. A name or number
   isn't enough.
2. Check its hosts, mounts, snapshots, replication, backups and any legal hold. **If you
   aren't sure, stop.**
3. Make sure its hosts can't write to it. Keep proof, along with a backup of anything you
   need.

## 3. Create the Links and Pairs

Use Dell's guide for your **exact hardware and setup**. Check the remote array, SRDF group,
mode, ports and every pair **before each step**. Get approval, and have a second person check
the copy direction.

## 4. Start the First Copy

1. Check the source, target and hosts **one last time**.
2. Follow one approved step in Dell's guide. Don't skip prompts or use force.
3. Watch both arrays, the links, cache and host performance. If anything unexpected
   happens, **stop and contact Dell Support**. Don't reverse the copy.
4. Don't use R2 for recovery until **every pair** is ready, and consistency and invalid
   tracks have been checked.

## 5. Prove That It Works

Set up alerts, including for **missing data**. Use an approved test that won't change
production, then check the whole app from a protected copy. **Don't use a real failover as a
test.** Record how old the data is and how long recovery takes.

---

## See also

- [Srdf A — Procedures](../operations/procedures/)
- [Srdf A — Common Issues](../troubleshooting/common-issues/)
- [Srdf A — How It Works](../architecture/how-it-works/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- Invalid tracks were checked on **both sides**
- The app owners have checked their data
