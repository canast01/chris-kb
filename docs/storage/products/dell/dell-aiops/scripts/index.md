---
tags:
  - dell
  - operations
description: "A Dell AIOps (formerly CloudIQ) health check script, how to write safe checks, and why eight old scripts were removed."
---
# Dell AIOps — Scripts

<div class="kb-summary">
The one script to use, how to write a safe check of your own, and why the old CloudIQ scripts were removed.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

!!! danger "Eight old CloudIQ scripts were removed. Don't use saved or scheduled copies"
    **The scheduled health check said "OVERALL: OK" even when its alert and system lookups both failed.** If you used it, it may have missed real problems. Check your systems by hand today. Set up alerts another way and test that they arrive, **then** turn off the old copies. Recheck any change that one of these scripts helped approve.

```d2
direction: down
r: "The script reads Dell AIOps"
q: "Did every lookup work,\nand is the data recent?" {shape: diamond}
u: "UNKNOWN: check by hand"
b: "Is any system not Good?" {shape: diamond}
w: "Tell the storage team"
o: "Record it. This isn't a change approval"
r -> q
q -> u: "No or not sure"
q -> b: "Yes"
b -> w: "Yes"
b -> o: "No"
```

## The script to use

**aiops_health.py**, on the [Dell APEX scripts page](../../apex-storage-as-a-service/operations/scripts.md). It only reads.

- It signs in with a client ID and secret from environment variables. Load them from your vault
- It checks each system's `health_state` and `last_contact_timestamp`
- **0** means all systems are Good and recent. **2** means one isn't Good. **3** means UNKNOWN: check by hand, and **don't treat it as healthy**

It was tested with test data only, not a real Dell AIOps account. Check its answer by hand before you rely on it.

To find systems that are missing from Dell AIOps, use the list check in [Health Checks](../operations/health-checks.md#find-missing-systems).

## Why the old scripts were removed

We tested seven of the eight with **fake** replies that couldn't connect to anything:

| Script | Wrong result |
|---|---|
| `cloudiq_health.sh` (scheduled) | Said **"OVERALL: OK"** when the lookups failed. It also did this for an error message, no systems or a missing health score |
| `cloudiq_postcheck.sh` | Said **"All checks healthy"** when the alert lookup failed |
| `cloudiq_daily_check.sh` | Said **"OK"** when the alert lookup failed or a health score was missing |
| `cloudiq_alert_summary.ps1` | Said **"OK"** for an error message, and ignored `ERROR` alerts |
| `cloudiq_system_health.ps1` | Said **"OK"** for an error message, no systems or a missing health score |
| `cloudiq_alert_poller.py` | Said **"No active alerts"** for an error message |
| `cloudiq_precheck.sh` | Never gave a final answer for a named system |

**Why:** when a lookup failed, some alert counts were blank. Inside `[[ ]]`, Bash treats a blank number as **0**, so a failed check looked like "no alerts". Two scripts also treated a missing storage forecast as **9,999 days of space left**. The eighth, `cloudiq_triage.sh`, wasn't tested. It could say its data was saved even if a lookup failed, so it was removed too.

## If you write your own checks

- Return **UNKNOWN** and an error code for failed lookups, error messages, and blank, missing or unexpected data. **Never turn missing data into 0 or OK**
- In Bash, check that a count is a number before you compare it
- Check that every expected system is listed and its data is recent. Count **every** alert level, including ones you don't recognise
- Take addresses and field names from Dell's API reference, not from examples on other sites
- Never put passwords, client secrets or access tokens in a script or command, and keep certificate checks on
- Test healthy, faulty, failed, blank and incomplete results

This list is general safety guidance.

## See also

- [Health Checks](../operations/health-checks.md)
- [CLI and API Reference](../cli-reference/index.md)
- [Dell AIOps — Overview](../index.md)
