---
tags:
  - servicenow
description: "How to decide on a rollback safely: stop changes, protect the current data, get help, and agree on a plan before restoring anything."
---
# Rollback Procedure

<div class="kb-summary">
Restores a system to its last known-good state when a change produces failures, instability, or unacceptable risk. A rollback can erase newer data, so protect the current data and agree on a plan before choosing one.

*Applies to: ServiceNow*
</div>

## Before a Rollback

!!! danger "Rollback commands removed: they could erase newer data"
    The old steps overwrote databases and restored a whole VM without protecting the current data. **Don't use saved or printed copies.** Uninstalling an update or changing settings can also cause an outage, so use the vendor's guide for your exact version.

```d2
direction: down

problem: "A change, upgrade or system has failed" {shape: rectangle}
stop: "Stop making changes\nRecord the errors and what's affected" {shape: rectangle}
protect: "Protect the current data, including anything\nnewer than the last backup or snapshot" {shape: rectangle}
sure: "Is the current data protected,\nand is the copy tested?" {shape: diamond}
help: "Don't roll back, restore or fail over\nGet help from the data owner and vendor" {shape: rectangle}
agree: "Have the incident lead, data owner and vendor\napproved a plan and a way to undo it?" {shape: diamond}
follow: "Follow the approved plan" {shape: rectangle}
check: "Check the app and its data with their owners\nKeep all copies until they agree" {shape: rectangle}

problem -> stop -> protect -> sure
sure -> help: "No or not sure"
help -> protect: "With their help"
sure -> agree: "Yes"
agree -> help: "No"
agree -> follow: "Yes"
follow -> check
```

*This is a general safety rule, not a vendor procedure.*

1. Contact your incident lead, the data owner and the vendor.
2. Stop changes and automatic cleanup. Pause backup and snapshot expiry if your backup team agrees it's safe.
3. List what has changed since the backup or snapshot, and protect anything that exists only on the live system.
4. If you can, restore to a **separate, isolated** system and have the owner check the data there first.
5. Agree on the steps, who can stop the work, and how to undo it.

## After a Rollback

- Have the application and data owners check it, including any data added since the backup. Running services don't prove that the data is right.
- If any check fails or you aren't sure, stop and get help. Don't start another restore.
- Keep every backup, snapshot and log until the data owner and incident lead agree that they can be removed.

## Rollback Checklist

| Step | Done |
|---|---|
| Decision made by on-call lead or change manager | ☐ |
| Rollback method selected | ☐ |
| Stakeholders notified of rollback | ☐ |
| Rollback executed | ☐ |
| Post-rollback validation complete | ☐ |
| Services confirmed stable | ☐ |
| Application team confirmed OK | ☐ |
| Monitoring alerts cleared | ☐ |
| Newer data protected **before** the rollback | ☐ |
| Data owner and incident lead approved what happens to each snapshot | ☐ |
| Change ticket updated to "Rolled Back" | ☐ |
| Incident / PIR ticket opened | ☐ |

## Post-Rollback Actions

1. **Incident ticket** — document what failed and the timeline
2. **Root cause analysis** — identify why the change caused failure
3. **Re-plan the change** — fix the root cause before re-scheduling
4. **PIR** — for Sev1/Sev2 impact events
5. **Test in staging** — validate the fix in non-production first
