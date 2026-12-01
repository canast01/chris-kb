---
tags:
  - dell
  - operations
description: "Why the Dell PowerScale scripts were removed, and how to check the system by hand."
---
# PowerScale — Scripts

<div class="kb-summary">
Why the Dell PowerScale scripts were removed, and how to check the system by hand.

*Applies to: PowerScale (Isilon) 9.x*
</div>
![PowerScale — Scripts](../../../../../assets/storage-dell-powerscale-operations-scripts.svg)

## Before you begin

- **Access:** sign in to Dell PowerScale with your own account. View-only access is enough for most of these checks
- **Guide:** have the vendor's guide for your exact model and software version
- **List:** know every part, connection and replica you expect to see
- **Stop if:** anything is blank, missing, out of date or unclear. Don't start or sign off a change

---

## Why the scripts were removed

!!! danger "All 12 scripts were removed. Don't use saved or scheduled copies"
    **At least one could say everything was fine when it had no useful data.** Check the system by hand today. Set up alerts another way and test that they arrive, **then** turn off the old copies. Check by hand until then. Recheck any change that one of these scripts helped approve or sign off.

We tested five of the 12 scripts with **fake** commands that couldn't connect to any system. They all gave the right answer for healthy and faulty test data, but could also give a false pass. We also ran the SyncIQ check, but its results don't count. The other 6 weren't tested, so they were removed too. These tests used sample data, not a real system.

| Script | False result |
|---|---|
| Pre-change check | **"Safe to proceed"** when every SSH command failed, the output was blank or it only had header rows |
| Post-change check | **"All checks healthy"** when every SSH command failed, the output was blank or it only had header rows. It also passed an error message |
| Scheduled check (`ps_health.sh`) | **"OVERALL: OK"** when every SSH command failed, the output was blank or it was an error message |
| Daily check | **"STATUS: OK"** in the same three cases as the scheduled check |
| Cluster check (Perl) | **"STATUS: OK"** when every SSH command failed, the output was blank, it only had header rows or it was an error message |

**Why this happened:** the scripts only looked for signs of a problem. If they got no useful data, they found no problems and passed. The SyncIQ check failed on healthy test data because this test computer had an older version of Bash. Its results don't count. Some of the removed scripts accepted any SSH host key, so they could have connected to the wrong system.

## Check Dell PowerScale by hand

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
2. **Nodes:** every expected node is listed and healthy.
3. **Drives and space:** every drive, storage pool and storage space figure is shown.
4. **Events and jobs:** every open event has been read, and any failed or running jobs have been checked.
5. **SyncIQ:** every expected policy is listed, and its last successful sync is recent enough.
6. **If anything is missing, out of date, faulty or unclear, stop.** Don't restart, reset, remove or delete anything to clear a problem. Contact the vendor's support team.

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

- [Powerscale — Procedures](../procedures/)
- [Powerscale — CLI Reference](../cli-reference/)
- [Powerscale — Health Checks](../health-checks/)
