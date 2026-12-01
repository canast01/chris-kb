---
description: "Why the CloudIQ scripts were removed, and how to check Dell AIOps by hand."
tags:
  - dell
  - operations
---
# Dell CloudIQ Scripts

<div class="kb-summary">
Why the CloudIQ scripts were removed, and how to check Dell AIOps by hand.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>
![Dell CloudIQ Scripts](../../../../../assets/storage-dell-cloudiq-operations-scripts.svg)

## Before you begin

- **Access:** sign in to Dell AIOps (formerly CloudIQ) with your own account. View-only access is enough for most of these checks
- **List:** have your own up-to-date list of every storage system you expect to see
- **Other access:** be able to check the storage systems themselves, in case Dell AIOps is missing data or out of date
- **Stop if:** anything is blank, missing, out of date or unclear. Don't start or sign off a change

---

## Why the scripts were removed

!!! danger "All eight scripts were removed. Don't use saved or scheduled copies"
    **The scheduled health check said "OVERALL: OK" even when its alert and system lookups both failed.** If it was used for monitoring, it may have missed real problems. Check your systems by hand today. Set up alerts another way and test that they arrive, **then** turn off the old copies. Check by hand until then. Recheck any change that one of these scripts helped approve or sign off.

We tested seven scripts with **fake** replies that couldn't connect to anything. Six gave the right result for healthy and faulty test data. The pre-change check never gave a final answer when a system was named, even for a healthy one. These tests used sample data, not a real Dell AIOps account.

| Script | Wrong result |
|---|---|
| `cloudiq_health.sh` (scheduled) | Said **"OVERALL: OK"** when the lookups failed. It also did this for an error message, no systems or a missing health score |
| `cloudiq_postcheck.sh` | Said **"All checks healthy"** when the alert lookup failed |
| `cloudiq_daily_check.sh` | Said **"OK"** when the alert lookup failed or a health score was missing |
| `cloudiq_alert_summary.ps1` | Said **"OK"** for an error message, and ignored `ERROR` alerts |
| `cloudiq_system_health.ps1` | Said **"OK"** for an error message, no systems or a missing health score |
| `cloudiq_alert_poller.py` | Said **"No active alerts"** for an error message |
| `cloudiq_precheck.sh` | Never gave a final answer for a named system |

**Why this happened:** when a lookup failed, some alert counts were blank. Inside `[[ ]]`, Bash treats a blank number as **0**, so a failed check looked like "no alerts". Two scripts also treated a missing storage forecast as **9,999 days of space left**. The eighth script, `cloudiq_triage.sh`, wasn't tested. It could say its data was saved even if a lookup failed, so it was removed too.

## Check Dell AIOps by hand

```d2
direction: down

list: "Compare Dell AIOps with your own list\nof every storage system" {shape: rectangle}
all: "Is every system listed, connected\nand recently updated?" {shape: diamond}
score: "Are the scores, alerts and storage\nforecasts clear and up to date?" {shape: diamond}
direct: "Check the storage system itself\nGet help if you aren't sure" {shape: rectangle}
fault: "Are there any faults or warnings?" {shape: diamond}
fix: "Tell the storage team\nFollow the product's support guide" {shape: rectangle}
record: "Record what you checked and when\nThis doesn't approve a change" {shape: rectangle}

list -> all
all -> direct: "No or not sure"
all -> score: "Yes"
score -> direct: "No or not sure"
score -> fault: "Yes"
direct -> fault: "After checking it"
direct -> fix: "Still not sure"
fault -> fix: "Yes"
fault -> record: "No"
```

*This flow is a general safety rule, not a Dell procedure.*

1. Compare the systems in Dell AIOps with **your own list**. Dell says that systems with **expired contracts** are removed from the other standard views. A short or empty list **isn't a pass**.
2. On the Connectivity page, look for **Lost Connection** and **Install Base Issues**. A system under Lost Connection has stopped sending data.
3. Check each system's **Last Contact Time**. Some data updates more often than other data, so check the times in Dell's guide.
4. Check the health scores using the table below. **A good score doesn't rule out a fault.**
5. Read every open alert and health issue, and check the storage forecasts. **A missing forecast doesn't mean there's plenty of space.**
6. If anything is missing, out of date, gray or unclear, **check the storage system itself**. Contact its support team if you're still not sure.

| What you see | What Dell says it means |
|---|---|
| 95–100 (green) | Good |
| 71–94 (yellow) | Fair |
| 0–70 (red) | Poor |
| **Gray with a number** | **There's a connection problem, so the score is uncertain.** Check the connection |
| **A blue dash** | The system was added recently and doesn't have a score yet |

Some of the old scripts used limits of 75 or 80, which don't match these ranges.

## Set up and test alerts

- **By default, health issue emails only cover issues worth -30 points or worse.** Smaller issues may not send an email, so choose a setting that suits your systems.
- Check who gets the emails, and whether a filter, daily limit, or daily or weekly summary could hide or delay them. A filter can leave out whole systems or products.
- **Don't make Dell AIOps your only alert.** Set up alerts on the storage systems too, where they support it. Dell AIOps may not show new problems on a system that has stopped sending data.
- Test that alerts reach the right people, and make sure someone notices if they stop.

## If you write your own checks

- Return **UNKNOWN** and an error code for failed lookups, error messages, and blank, missing or unexpected data. **Never turn missing data into 0 or OK.**
- In Bash, check that a count is a number before you compare it. `[[ "" -gt 0 ]]` doesn't stop the script. It treats the blank as 0.
- Check that every expected system is listed and its data is recent. Count **every** alert level, including ones you don't recognise.
- Never put passwords, client secrets or access tokens in a script or command.
- Test healthy, faulty, failed, blank and incomplete results. A script can't approve a change. Someone must check the results.

**Source:** *Dell AIOps: A Detailed Review* (H15691.13, September 2026) covers the connection states, health scores, expired contracts, and email settings and filters. The other advice is general safety guidance.

---

## See also

- [Cloudiq — Procedures](../procedures/)
- [Cloudiq — CLI Reference](../cli-reference/)
- [Cloudiq — Health Checks](../health-checks/)
