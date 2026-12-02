---
tags:
  - dell
  - operations
---
# RecoverPoint — Backup & Restore

*Applies to: Dell EMC Storage*
![RecoverPoint — Backup & Restore](../../../../../assets/storage-dell-recoverpoint-operations-backup-restore.svg)

```bash
# Connect to RecoverPoint appliance
ssh admin@rpa01.example.com

# List consistency groups
get_groups

# Add a bookmark to a specific CG
bookmark_image groups=CG_PROD_SQL bookmark=Pre-Patch-2026-05-08 consistency_type=crash_consistent

# List bookmarks for a CG
get_images group=CG_PROD_SQL
```

```mermaid
sequenceDiagram
    participant Admin
    participant RP as RecoverPoint
    participant Journal as Journal Store
    participant AccessHost as Access Host

    Admin->>RP: Enable Image Access (Logged Access, read-only)
    RP->>Journal: Identify requested journal point
    Journal->>RP: Acknowledge — image ready
    RP->>AccessHost: Present volume at selected point in time
    AccessHost->>AccessHost: Volume visible as disk
    Admin->>AccessHost: Mount volume / browse data / validate
    Admin->>RP: Disable Image Access
    RP->>AccessHost: Remove volume
    RP->>Journal: Resume normal journal write processing
    Note over RP: Replication was not interrupted
```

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

- [Recoverpoint — Procedures](../procedures/)
- [Recoverpoint — Health Checks](../health-checks/)
- [Recoverpoint — Common Issues](../../troubleshooting/common-issues/)
