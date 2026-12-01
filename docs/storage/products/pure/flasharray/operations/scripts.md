---
tags:
  - operations
  - pure
description: "Why the Pure FlashArray scripts were removed, and how to check the system by hand."
---
# FlashArray — Scripts

<div class="kb-summary">
Why the Pure FlashArray scripts were removed, and how to check the system by hand.

*Applies to: FlashArray Purity 6.x*
</div>
![FlashArray — Scripts](../../../../../assets/storage-pure-flasharray-operations-scripts.svg)

## Before you begin

- **Access:** sign in to Pure FlashArray with your own account. View-only access is enough for most of these checks
- **Guide:** have the vendor's guide for your exact model and software version
- **List:** know every part, connection and replica you expect to see
- **Stop if:** anything is blank, missing, out of date or unclear. Don't start or sign off a change

---

## Why the scripts were removed

!!! danger "All 10 scripts were removed. Don't use saved or scheduled copies"
    **At least one could say everything was fine when it had no useful data.** Check the system by hand today. Set up alerts another way and test that they arrive, **then** turn off the old copies. Check by hand until then. Recheck any change that one of these scripts helped approve or sign off.

We tested three of the 10 scripts with **fake** commands that couldn't connect to any system. They all gave the right answer for healthy and faulty test data, but could also give a false pass. The other 7 weren't tested, so they were removed too. These tests used sample data, not a real system.

| Script | False result |
|---|---|
| Pre-change check | **"Safe to proceed"** when the first check worked but later results were blank |
| Post-change check | **"Change completed successfully"** when the first check worked but later results were blank or only had header rows |
| Daily check | **"All drives healthy"** and no failure code, in the same cases as the post-change check |

**Why this happened:** the scripts only looked for signs of a problem. If they got no useful data, they found no problems and passed. All three failed when later checks returned an error message, but only because it contained the word **"error"**. A different message might pass. If a later command failed, they stopped without a final answer.

## Check Pure FlashArray by hand

```d2
direction: down

list: "List everything you expect to see\nNodes, drives, controllers and replication" {shape: rectangle}
data: "Did every check give a complete,\nclear and up-to-date result?" {shape: diamond}
unknown: "Treat it as UNKNOWN\nDon't start or sign off a change" {shape: rectangle}
fault: "Are there any faults or warnings,\nor is anything missing?" {shape: diamond}
help: "Tell the storage team\nContact the vendor's support team" {shape: rectangle}
person: "Someone checks the results\nusing the vendor's guide" {shape: rectangle}

list -> data
data -> unknown: "No or not sure"
unknown -> help
data -> fault: "Yes"
fault -> help: "Yes or not sure"
fault -> person: "No"
```

*This is a general safety rule, not a vendor procedure.*

1. Use the system's own management tools. Make sure you're on the **right system** and the data is **up to date**.
2. **Controllers and hardware:** every expected part is listed and healthy.
3. **Drives and space:** every drive is healthy, and storage space is shown.
4. **Alerts:** every open alert has been read, not just the critical ones.
5. **Replication and pods:** every expected connection, pod and replica is listed and up to date.
6. **Hosts:** ask the server team to check that every expected path works.
7. **If anything is missing, out of date, faulty or unclear, stop.** Don't restart, reset, remove or delete anything to clear a problem. Contact the vendor's support team.

**If a change is already running,** don't stop it suddenly. Check the system directly, and contact the vendor's support team if you aren't sure.

## If you write your own checks

- Return **UNKNOWN** and an error code for failed commands, timeouts, error messages, and blank, incomplete or unexpected results. A table with only header rows isn't a pass.
- Check that you got **every expected item**. Only accept healthy values listed in the vendor's guide for your version.
- **Don't treat "no faults found" as a pass.** The check must also prove that it got complete, up-to-date data.
- Don't hide errors, for example with `2>/dev/null` or `|| true`. Save each command's result before doing anything else.
- Never put passwords or access tokens in scripts or commands, or turn off certificate or SSH host key checks.
- Don't write, change or delete anything during a check.
- Test healthy, faulty, failed, blank, header-only and error results. Then test it safely on a real system. **A script can't approve a change. Someone must check the results.**

---

## See also

- [FlashArray — Procedures](../procedures/)
- [FlashArray — CLI Reference](../cli-reference/)
- [FlashArray — Health Checks](../health-checks/)
