---
tags:
  - dell
  - operations
description: "Read-only SRDF/S checks that help you find failed queries, missing pairs and risky settings."
---
# SRDF/S — Health Checks

<div class="kb-summary">
Read-only SRDF/S checks that help you find failed queries, missing pairs and risky settings.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Query both sites" {shape: rectangle}
s2: "Compare every pair, mode and state" {shape: rectangle}
s3: "Check consistency and link settings" {shape: rectangle}
s4: "Check hosts, delays and recovery copies" {shape: rectangle}
s5: "Record and assign each problem" {shape: rectangle}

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

!!! danger "An empty result isn't healthy"
    The query may have failed. **Don't use filters that hide good or bad pairs, or count
    matching words.** Read every pair on both arrays.

## Run This Routine

1. Check the array IDs, groups and SRDF setup on **both sides**.
2. Run the query below at each site. **If it says `CHECK FAILED`, find out why** without
   changing replication.
3. Compare **every pair** with your approved list. Check its role, mode, state, links and
   invalid tracks. Investigate any missing or extra pair.
4. Check that every SRDF/S pair is in **synchronous mode** and `Synchronized`. `Consistent`
   is normal for asynchronous pairs, so it's **not an SRDF/S pass**.
5. Check that consistency protection is on, and covers **every device the app uses**. On
   **each host that needs them**, check that `storrdfd` and `storapid` work, and the group's
   list of devices is up to date. Don't restart a daemon, or turn protection on or off,
   during a check.
6. Check **domino mode, autolink recovery and link limbo** against your approved design.
7. Compare write delays and every link with **your own tested limits**. Don't use fixed
   limits from old pages.
8. Check host access and paths at both sites. If a host tool isn't installed or fails,
   that's **unknown**, not healthy.
9. Check that R2 can be protected, and that there's a recent, tested backup on another
   system.
10. Check that **failed queries, missing pairs and old data** raise alerts. Record who owns
    each problem.

## Query an SRDF/S Group

```bash
# Read-only. Use the approved device group name, and run this at each site.
group="REPLACE_WITH_APPROVED_GROUP"
if [ "$group" = "REPLACE_WITH_APPROVED_GROUP" ]; then
  echo "CHECK FAILED: set the approved group name first"
elif ! result=$(symrdf -g "$group" query); then
  echo "CHECK FAILED: the query didn't work. This side's state is unknown."
elif [ -z "$result" ]; then
  echo "CHECK FAILED: the query returned nothing. This side's state is unknown."
else
  printf '%s\n' "$result"
  echo "Query worked. Read every pair and compare it with the approved list."
  echo "This doesn't prove that a change or failover is safe."
fi
```

```text title="Expected output"
Example of the last lines. Your pair details appear above them:
Query worked. Read every pair and compare it with the approved list.
This doesn't prove that a change or failover is safe.
```

| Result | What to do |
|---|---|
| `Query worked` | **Read every pair.** This isn't a health result |
| `CHECK FAILED` | Find out why. **That side's state is unknown** |

This covers **one device group**. Make sure your checks include every pair and any other
groups. For another type of group, get its read-only query from Dell's guide. The script's
logic was tested with a fake `symrdf` command, **not on real arrays**.

## Understand `verify`

**Check one state at a time, and read the whole message.** Only `All devices` means every
device **in that group** is in that state. With several states, **each device can be in any
of them**. None of these results cover missing pairs, or show which copy has the right data.

## If You Find a Problem

Save the results from both arrays, if you can reach them. Protect every copy, then tell the
incident lead and contact Dell Support. **Don't repair a link, resume, resync or change modes
yet.** Check the automatic settings first, and follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change). If there's an immediate
danger, **follow your emergency plan**.

---

## See also

- [Srdf S — Procedures](../procedures/)
- [Srdf S — CLI Reference](../cli-reference/)
- [Srdf S — Common Issues](../../troubleshooting/common-issues/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
