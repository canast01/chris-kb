---
description: "Why the Data Domain scripts were removed, and how to check the system and its backups by hand."
tags:
  - dell
  - operations
---
# Dell Data Domain Scripts

<div class="kb-summary">
Why the Data Domain scripts were removed, and how to check the system and its backups by hand.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Dell Data Domain Scripts](../../../../../assets/storage-dell-data-domain-operations-scripts.svg)

## Before you begin

- **People:** involve the backup and storage teams
- **Access:** sign in with your own account. View-only access is enough for most of the Data Domain checks. The backup team needs its own access to check backups and test restores
- **Guide:** have Dell's guide for your exact model and software version
- **List:** know every Data Domain, backup and copy you expect to see
- **Stop if:** anything is blank, missing, out of date or unclear. Don't start or sign off a change

---

## Why the scripts were removed

!!! danger "All nine scripts were removed. Don't use saved or scheduled copies"
    **Four of them passed even when every SSH command failed.** They could say that everything was fine even when they couldn't reach the Data Domain. Check the system and its backups by hand today. Set up alerts another way and test that they arrive, **then** turn off the old copies. Check by hand until then. Recheck any change that one of these scripts helped approve or sign off.

We tested six scripts with **fake** commands that couldn't connect to any system. Five gave the right answer for healthy and faulty test data, but all five could also give a false pass. These tests used sample data, not a real Data Domain.

| Script | False result |
|---|---|
| Pre-change check | **"Safe to proceed"** when every SSH command failed. It did the same when every result was blank, only had a header row, or said "Permission denied" without an error code |
| Post-change check | **"All checks healthy"** in the same four cases. Its optional version check wasn't tested |
| Daily check | **"STATUS: OK"** in the same four cases |
| Scheduled check (`dd_health.sh`) | **"OVERALL: OK"** in the same four cases |
| Alert check (`dd_health_check.sh`) | **"No active alerts"** when every result was blank, only had a header row, or said "Permission denied" without an error code. If SSH failed, it stopped without a final answer |

**Why this happened:** the scripts only looked for signs of a problem. If they got no useful data, they found no problems and passed. The DD Boost check failed on healthy test data because this test computer had an older version of Bash, so its results don't count. The other three weren't tested.

Some of the removed scripts accepted any SSH host key, so they could have connected to the wrong system. One kept the API password in the script. **If you saved a real password there, tell your security team.** Find out what else uses that account. Then plan the password change so it doesn't stop backups or monitoring.

## Check Data Domain by hand

```d2
direction: down

list: "List every Data Domain, backup\nand copy you expect to see" {shape: rectangle}
data: "Did every check give a complete,\nclear and up-to-date result?" {shape: diamond}
unknown: "Treat it as UNKNOWN\nDon't start or sign off a change" {shape: rectangle}
fault: "Are there any faults or warnings,\nor is anything missing?" {shape: diamond}
help: "Don't delete backups or start cleaning\nTell the backup team and Dell support" {shape: rectangle}
restore: "Did a test restore work\nin a safe, separate place?" {shape: diamond}
person: "Someone checks the results\nusing Dell's guide" {shape: rectangle}

list -> data
data -> unknown: "No or not sure"
unknown -> help
data -> fault: "Yes"
fault -> help: "Yes or not sure"
fault -> restore: "No"
restore -> help: "No or not sure"
restore -> person: "Yes"
```

*This is a general safety rule, not a Dell procedure.*

1. Use the Data Domain's own management tools. Make sure you're on the **right system** and the data is **up to date**.
2. **Alerts:** read every open alert, not just the critical ones.
3. **Hardware and disks:** check that every expected part is listed and healthy.
4. **File system and space:** check that the file system is working and the storage space is shown.
5. **Replication:** check that every expected copy is listed, and that its last successful copy is recent enough.
6. **Backups:** in the backup software, check that every expected backup and copy has finished. Look for missed jobs and warnings.
7. **Restores:** have the backup team test a restore in a **safe, separate place**. Don't overwrite live data. A backup marked "successful" doesn't prove that it can be restored.
8. **If anything is missing, out of date, faulty or unclear, stop.** Don't delete backups or snapshots, start cleaning, or restart or reset anything to clear a problem. Contact the backup team and Dell support.

**If backups were deleted by mistake,** don't delete anything else. Contact Dell support **straight away**, and ask whether cleaning should be stopped.

**If a change is already running,** don't stop it suddenly. Check the Data Domain directly, and contact Dell support if you aren't sure.

## If you write your own checks

- Return **UNKNOWN** and an error code for failed commands, timeouts, error messages, and blank, incomplete or unexpected results. A table with only header rows isn't a pass.
- Check that you got **every expected item**. Only accept healthy values listed in Dell's guide for your version.
- **Don't treat "no faults found" as a pass.** The check must also prove that it got complete, up-to-date data.
- Don't hide errors, for example with `2>/dev/null` or `|| true`. Save each command's result before doing anything else.
- Never put passwords or access tokens in scripts or commands, or turn off certificate or SSH host key checks.
- Don't write, change or delete anything during a check.
- Test healthy, faulty, failed, blank, header-only and error results. Then test it safely on a real system. **A script can't approve a change. Someone must check the results.**

This page is general safety guidance. It wasn't checked against a Data Domain guide.

---

## See also

- [Data Domain — Procedures](../procedures/)
- [Data Domain — CLI Reference](../cli-reference/)
- [Data Domain — Health Checks](../health-checks/)
