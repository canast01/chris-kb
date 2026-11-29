---
tags:
  - dell
  - operations
description: "Health checks for APEX storage: Dell AIOps health, recent contact, host paths and your agreement."
---
# APEX Storage as a Service — Health Checks

<div class="kb-summary">
Health checks for APEX storage: Dell AIOps health, recent contact, host paths and your agreement.

*Applies to: APEX Storage-as-a-Service*
</div>
![Daily Checks](../../../../../assets/storage-dell-apex-storage-as-a-service-hc-daily-checks.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Agreement:** check your Dell agreement for who does each task, and for response times
- **Changes:** get approval before you change firewalls, hosts or storage

---

## Run This Routine

1. **Health:** run `aiops_health.py`, and look into exit codes 2 and 3
2. **Recent contact:** check that each system reported recently
3. **Host paths:** check the multipath, iSCSI or Fibre Channel status on your hosts
4. **Maintenance:** check for planned work with your Dell contact
5. **Capacity and billing:** use the reports named in your Dell agreement
6. **Support cases:** review any open cases

---

## Daily Checks

![Daily Checks](../../../../../assets/storage-dell-apex-storage-as-a-service-hc-daily-checks.svg)

| Check | What to look for |
|---|---|
| [ ] System health | Every system is listed and "Good" |
| [ ] Last contact | Every system reported recently. An old "Good" result proves nothing about today |
| [ ] Host paths | Every path you expect is working |
| [ ] Capacity | Usage is within the limits in your agreement |

## Health Check Commands

![Health Check Commands](../../../../../assets/storage-dell-apex-storage-as-a-service-hc-health-check-commands.svg)

Get the script from the [Scripts](../scripts/) page.

```bash
# Load AIOPS_CLIENT_ID and AIOPS_CLIENT_SECRET from your password vault first.
# Don't type the secret in a command: it can be saved in your shell history.
python3 aiops_health.py
echo "Exit code: $?"
```

```text title="Example output (test data)"
OK: all 2 systems are Good and reported recently
Exit code: 0
```

| Exit code | Meaning | What to do |
|---|---|---|
| 0 | Every system was returned, reported recently and is "Good" | No action |
| 2 | At least one system isn't "Good" | Check it in Dell AIOps and contact Dell if needed |
| 3 | UNKNOWN: an error, or data that's missing, incomplete, repeated or out of date | Check by hand. **Don't treat it as healthy** |

## Change Readiness

- [ ] You know who does each part of the change, and Dell has confirmed anything unclear
- [ ] The change doesn't overlap with planned maintenance
- [ ] There's enough capacity under your agreement
- [ ] The health check returned 0
- [ ] You've saved the current host path status to compare later

## Post-Change Validation

![Post-Change Validation](../../../../../assets/storage-dell-apex-storage-as-a-service-hc-post-change-validation.svg)

- [ ] The health check returned 0, using data from **after** the change
- [ ] Every expected host path is working
- [ ] Application owners confirmed that their applications work
- [ ] Capacity changed only as expected

---

## Verify

- Save the results and exit code in the change record
- Treat missing or old data as UNKNOWN, not as healthy

---

## See also

- [Apex Storage As A Service — Procedures](../procedures/)
- [Apex Storage As A Service — CLI Reference](../cli-reference/)
- [Apex Storage As A Service — Common Issues](../../troubleshooting/common-issues/)
