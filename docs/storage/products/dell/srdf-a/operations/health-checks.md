---
tags:
  - dell
  - operations
description: "Read-only SRDF/A checks that help you find failed queries, missing pairs and hidden risks."
---
# SRDF/A — Health Checks

<div class="kb-summary">
Read-only SRDF/A checks that help you find failed queries, missing pairs and hidden risks.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Query both sites" {shape: rectangle}
s2: "Compare every pair" {shape: rectangle}
s3: "Check invalid tracks on both sides" {shape: rectangle}
s4: "Check hosts, links and recovery copies" {shape: rectangle}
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

!!! danger "No errors doesn't mean healthy"
    A query can fail, leave pairs out, or report just one good pair. **Read every pair on
    both arrays.** If you can't check one side, its state is unknown.

## Run This Routine

1. Check the array IDs, SRDF group, device group and setup on **both sides**.
2. Run the query below at each site. **If it says `CHECK FAILED`, find out why.** Don't
   change replication to fix the check.
3. Compare **every pair** with your approved list. Check its role, mode, state and links,
   and investigate any missing or extra pair.
4. Check the tracks that haven't reached R2 and the invalid tracks on **both sides**. Use
   the guide for your version. `Consistent` **isn't enough on its own**.
5. Check whether consistency protection is on, and covers **every device the app uses**. If
   it uses `storrdfd`, check **each host that needs it**. Make sure `storrdfd` and `storapid`
   work, and the group's list of devices is up to date. Don't restart a daemon, or turn
   protection on or off, during a check.
6. Check the cycles, links, cache, DSE and its pool against your normal levels. **Don't use
   lag limits from old pages.**
7. Check which hosts can write to each copy, and all their storage paths.
8. Check that R2 can be protected before a resync. Make sure there's a recent, tested backup
   on another system.
9. Check that alerts are sent for **failed queries, missing pairs and old data**. Record
   each problem, who owns it, and when it's due.

## Query an SRDF/A Group

```bash
# Read-only. Use the approved device group name, and run this at each site.
group="REPLACE_WITH_APPROVED_GROUP"
if [ "$group" = "REPLACE_WITH_APPROVED_GROUP" ]; then
  echo "CHECK FAILED: set the approved group name first"
elif ! result=$(symrdf -g "$group" query -rdfa); then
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

This query only covers one device group. **Check that it includes every pair**, then check
any other groups. If you use another type of group, get its read-only query from Dell's
guide. The script's logic was tested with a fake `symrdf` command, **not on real arrays**.

## Understand `verify`

| Check | What Dell's guide says |
|---|---|
| `verify` with **one** state | Says `All devices`, `Not All devices` or `None of the devices`. Only **`All devices`** means every device **in that group** is in that state |
| `verify` with **several** states | **Each device can be in any of them.** If you include `-suspended`, it can say `All devices` when every device is suspended |
| `verify -consistent` | Can miss changes R1 still needs from R2 |
| `verify -consistent -noinvalids` | Also checks for invalid tracks on R1 and R2 |

**Check one state at a time, and read the whole message.** `All devices` doesn't cover missing
pairs or other groups, and doesn't show which copy has the right data. Compare every pair
with your approved list. **Don't use it as approval for a change.** Get the full command and
return codes from Dell's guides.

## If You Find a Problem

Save the results from both arrays, if you can reach them. Protect every copy, then contact
the incident lead and Dell Support. **Don't resume, resync, split, swap, fail over or fail
back to see if it helps.** Use the [SRDF safety
steps](procedures.md#before-any-srdf-change).

---

## See also

- [Srdf A — Procedures](../procedures/)
- [Srdf A — CLI Reference](../cli-reference/)
- [Srdf A — Common Issues](../../troubleshooting/common-issues/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- Invalid tracks were checked on **both sides**
- The app owners have checked their data
