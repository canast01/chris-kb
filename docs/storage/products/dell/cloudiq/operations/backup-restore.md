---
tags:
  - dell
  - operations
---
# Dell CloudIQ Backup and Restore

*Applies to: Dell CloudIQ*
![Dell CloudIQ Backup and Restore](../../../../../assets/storage-dell-cloudiq-operations-backup-restore.svg)

The REST API is **read-only**: it reads inventory, configuration, performance and capacity data. It uses OAuth2. A user with the DevOps role creates an API key on the **Integrations** page (Admin menu) and selects **View Key** to get the Client ID and Client Secret. These are exchanged for an access token that lasts one hour; the client credentials last one year (Dell white paper H15691). Store the secret in a vault, not in scripts.

The endpoint paths and fields that were here aren't in Dell's documents used for this page. Take them from Dell's API reference: https://developer.dell.com/apis/products/analytics/cloudiq.

```bash
# Export audit log via CloudIQ portal
# Admin > Audit Log > Export as CSV
# Set date range: last 30 days (run monthly)

# Store exports with naming convention:
# cloudiq_audit_YYYYMM.csv
# Retain for minimum 90 days; 12 months if under PCI-DSS, HIPAA, or ISO 27001
```
```bash
# VM-level backup (example: ESXi snapshot before SCG update)
# Run from vCenter or via ESXCLI on the ESXi host

# Quiesce the SCG VM before snapshotting
# vCenter → SCG VM → Actions → Snapshots → Take Snapshot
# Name: "pre-update-YYYYMMDD"
# Enable: Snapshot the virtual machine's memory (optional)
# Enable: Quiesce guest file system (requires VMware Tools)

# For Veeam integration:
# Veeam → Jobs → Backup Job → Add SCG VM
# Recommended: daily backup; retain 7 days of restore points
```
Email notifications are set per user in **Admin > Settings > Notifications**: subscribe to event types, choose a daily or weekly digest, and limit emails per day. Webhooks are set on the **Integrations** page. The REST API is read-only and can't create notification rules.

## Before you begin

- **Access:** a Dell AIOps (CloudIQ) account with the Admin or Standard role, which every user needs to sign in. Webhooks and REST API keys on the **Integrations** page also need the DevOps role (Dell white paper H15691)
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

- [Cloudiq — Procedures](../procedures/)
- [Cloudiq — Health Checks](../health-checks/)
- [Cloudiq — Common Issues](../../troubleshooting/common-issues/)
