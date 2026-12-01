---
tags:
  - netapp
  - operations
description: "Automation scripts for Superna Eyeglass — DR test operations, configuration reporting, and SyncIQ health monitoring."
---
# Superna Eyeglass — Scripts

<div class="kb-summary">
Automation scripts for Superna Eyeglass — DR test operations, configuration reporting, and SyncIQ health monitoring.

*Applies to: Superna Eyeglass*
</div>
![Superna Eyeglass — Scripts](../../../../../assets/storage-netapp-superna-eyeglass-operations-scripts.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Superna Eyeglass — Procedures](../procedures/)
- [Superna Eyeglass — CLI Reference](../cli-reference/)
- [Superna Eyeglass — Health Checks](../health-checks/)
