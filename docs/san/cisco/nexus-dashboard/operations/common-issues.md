---
tags:
  - operations
  - san
---
# Cisco Nexus Dashboard — Operations Common Issues

*Applies to: Cisco MDS / NX-OS*
![Cisco Nexus Dashboard — Operations Common Issues](../../../../assets/san-cisco-nexus-dashboard-operations-common-issues.svg)

Log in to a node as `rescue-user`, then run:

```bash
acs health
acs show cluster
acs show nodes
acs version
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

!!! danger "Don't reset a cluster that isn't healthy"
    `acs reboot clean` **erases all Nexus Dashboard data on the node**, and
    `acs reboot factory-reset` resets the node. Don't use either to fix an unhealthy
    cluster: you could permanently lose data. Contact Cisco TAC instead. On a
    single-node cluster, `acs reboot clean` can also break the cluster (CSCwt42224).

See [Backup and Restore](../../operations/backup-restore/). Check the backup history in the web interface, and test the backup storage under **Admin > System Settings**.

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

## See also

- [Nexus Dashboard: Fabric Alerts, Severity, Acknowledgement, and Notification Policies](alerts.md)
- [Cisco Nexus Dashboard — Operations Backup & Restore](backup-restore.md)
- [Cisco Nexus Dashboard — Operations CLI Reference](cli-reference.md)
- [Nexus Dashboard — Operations](index.md)
- [Nexus Dashboard — Architecture](../../architecture/)
- [Nexus Dashboard — Initial Deployment](../../deploy/)
- [Nexus Dashboard — Security](../../security/)
- [Cisco Nexus Dashboard — Troubleshooting](../../troubleshooting/)
