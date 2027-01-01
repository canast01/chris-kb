---
tags:
  - dell
  - operations
---
# RecoverPoint — Backup & Restore

*Applies to: Dell EMC Storage*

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

- **Access:** an account for RecoverPoint, and one for the storage behind it if a step changes it
- **Timing:** some steps can interrupt service or change data. Read each one to the end, check what it affects, and use an approved window for changes
- **Not at the same time:** no upgrade or data move is running on the same systems
- **Notes:** save what you see before and after

---

---

## Verify

- The consistency groups are active, and copying
- The delay to the other side is back to normal
- There are no new alerts

---

## See also

- [Recoverpoint — Procedures](../procedures/)
- [Recoverpoint — Health Checks](../health-checks/)
- [Recoverpoint — Common Issues](../../troubleshooting/common-issues/)
