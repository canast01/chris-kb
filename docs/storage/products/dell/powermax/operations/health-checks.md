---
tags:
  - dell
  - operations
description: "Read-only PowerMax checks that help you find failed queries, missing items and hidden risks."
---
# PowerMax — Health Checks

<div class="kb-summary">
Read-only PowerMax checks that help you find failed queries, missing items and hidden risks.

*Applies to: PowerMax. Commands are from the Solutions Enabler guides named below. Check your version.*
</div>

```d2
direction: down

s1: "Compare every array with your list" {shape: rectangle}
s2: "Check directors, devices and paths" {shape: rectangle}
s3: "Check space, SRDF and snapshots" {shape: rectangle}
s4: "Check alerts and backups" {shape: rectangle}
s5: "Record and assign each problem" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

The command formats come from Dell's **Solutions Enabler 10.5 array controls guide (November
2026)**. The SnapVX command comes from the **10.0 SnapVX guide**. Get the guides for your
versions from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety advice. **Nothing
here was run on a real array.**

!!! danger "An empty result isn't healthy"
    The command may have failed. **Don't use filters that hide good results, or count
    matching words.** If you can't check something, its state is unknown.

## Run This Routine

1. Check the array IDs, models and software versions against your approved list.
   **Investigate any missing or extra array.**
2. Run the query below for **each array**. If it says `CHECK FAILED`, find out why. Don't
   change the array to fix the check.
3. Check **every** director, port, drive and device. Use your approved list, and the states
   in the guide for your version.
4. Check every host's storage paths. **A working path doesn't prove that they all work.**
5. Check space and growth in each storage resource pool. Compare delays and cache with your
   normal levels and Dell's advice. **Don't use fixed limits from old pages.**
6. Check every SRDF pair on **both arrays**:
   - For SRDF/S, use the [SRDF/S checks](../../srdf-s/operations/health-checks.md).
   - For SRDF/A, use the [SRDF/A checks](../../srdf-a/operations/health-checks.md).
   - For Metro and other setups, use Dell's guide.
7. Check snapshots, including their owners, links, restores and expiry. **Don't remove one
   just because it's old or has expired.** It may be needed to recover data.
8. Check alerts in Unisphere, and **when its data was last updated**. No alerts doesn't prove
   that everything is healthy.
9. Check that there's a recent, tested backup on another system. Make sure alerts are sent
   for **failed checks and missing data**. Record who owns each problem.

## Query an Array

```bash
# Read-only. Use the approved array ID. Run this for each array.
sid="REPLACE_WITH_APPROVED_ARRAY_ID"
if [ "$sid" = "REPLACE_WITH_APPROVED_ARRAY_ID" ]; then
  echo "CHECK FAILED: set the approved array ID first"
elif ! result=$(symcfg -sid "$sid" show); then
  echo "CHECK FAILED: the query didn't work. This array's state is unknown."
elif [ -z "$result" ]; then
  echo "CHECK FAILED: the query returned nothing. This array's state is unknown."
else
  printf '%s\n' "$result"
  echo "Query worked. Check the array ID, then read the full results."
  echo "This doesn't prove that the array is healthy or a change is safe."
fi
```

```text title="Expected output"
Example of the last lines. The array's details appear above them:
Query worked. Check the array ID, then read the full results.
This doesn't prove that the array is healthy or a change is safe.
```

| Result | What to do |
|---|---|
| `Query worked` | **Check the array ID, then read everything.** This isn't a health result |
| `CHECK FAILED` | Find out why. **That array's state is unknown** |

The script's logic was tested with a fake `symcfg` command, **not on a real array**. It
doesn't check everything in the routine.

## Other Read-Only Queries

Replace `SymmID` with the approved array ID. These formats are based on Dell's guides. **Check
each one in the guide for your version**, and read the full results, including errors.

```text
symcfg list
symcfg -sid SymmID list -srp -detail
symdisk list -sid SymmID
symsg list -sid SymmID
symsnapvx -sid SymmID list
```

`symstat` isn't in the three Solutions Enabler guides used for our PowerMax and SRDF reviews.
**That doesn't mean it's not a real command.** Find it in Dell's guide for your version
before you use it.

## If You Find a Problem

Save the results, and protect the data and recovery copies. Tell the incident lead and
contact Dell Support. **Don't delete, reset, resume or force anything to clear a warning.**
Use the [PowerMax safety steps](procedures.md#before-any-powermax-change). If there's an
immediate danger, **follow your emergency plan**.

---

## See also

- [Powermax — Procedures](../procedures/)
- [Powermax — CLI Reference](../cli-reference/)
- [Powermax — Common Issues](../../troubleshooting/common-issues/)

## Verify

- Every array and item was checked, and no query failed or left anything out
- SRDF pairs were checked on **both arrays**, using the right steps for their setup
- Each problem has an owner, and recovery copies are protected
