---
tags:
  - operations
  - san
---
# Cisco Nexus Dashboard — Operations Backup & Restore

*Applies to: Cisco MDS / NX-OS*
![Cisco Nexus Dashboard — Operations Backup & Restore](../../../../assets/san-cisco-nexus-dashboard-operations-backup-restore.svg)

!!! danger "Make a new backup if you used `acs backup`"
    `acs backup` isn't in Cisco's 4.3.1 troubleshooting guide, so your backups may be
    missing. Make a new backup and check that it's there.

**Back up (4.3.1):** set up a remote storage location under **Admin > System Settings > General**. Then make a backup or schedule one in the web interface. See Cisco's [backup steps](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/backing-up-and-restoring-your-nd.html).

- **Keep the encryption key in a password vault, not on the cluster.** If you lose it, the backup is useless, and Cisco can't recover it.
- **Config-only or Full:** check what each one includes. Full backups **don't encrypt** telemetry operational data, so encrypt that storage yourself.
- Check the backup history and the saved file. Also write down the version, the type and number of nodes, and the networks.

!!! danger "Before you restore"
    - **You can't undo a restore.** Make a new backup of the current system first.
    - Both systems must run the **same version**. Also check Cisco's rules for node
      count, size and deployment type.
    - On 4.3.1, **the cluster's name changes to the one in the backup**. Check anything
      that uses the current name.
    - On a **newly installed cluster**, the new cluster's logins are kept. Before
      4.1.1, the old cluster's logins were restored.
    - On a different system with different networks, choose **Do not restore persistent
      IP configs from this backup**.
    - After a Config-only restore, a newer switch policy can be missing from Nexus
      Dashboard **but still be on the switch**. Compare them before you deploy anything.

After the restore, do all of Cisco's [post-restore tasks](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/backing-up-and-restoring-your-nd.html), then run `acs health` as `rescue-user`.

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

- [Nexus Dashboard — Procedures](../procedures/)
- [Nexus Dashboard — Health Checks](../health-checks/)
- [Nexus Dashboard — Common Issues](../../troubleshooting/common-issues/)
