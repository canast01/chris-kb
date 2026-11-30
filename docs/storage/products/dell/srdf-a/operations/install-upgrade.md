---
tags:
  - dell
  - operations
---
# SRDF/A — Install & Upgrade

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](procedures.md#before-any-srdf-change) and Dell's guide for
    your version.

*Applies to: Dell EMC Storage*
![SRDF/A — Install & Upgrade](../../../../../assets/storage-dell-srdf-a-operations-install-upgrade.svg)

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** safe to run during business hours unless a step is marked ⚠ (causes interruption)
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

- [Srdf A — Procedures](../procedures/)
- [Srdf A — Health Checks](../health-checks/)
- [Srdf A — Deploy](../../deploy/)
