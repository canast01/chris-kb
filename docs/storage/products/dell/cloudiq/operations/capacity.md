---
tags:
  - dell
  - operations
description: "CloudIQ: Capacity Forecasting and Pool Utilisation reference covering Capacity Forecasting, Pool and Volume Utilisation, Threshold Alerts for Capacity..."
---
# CloudIQ: Capacity Forecasting and Pool Utilisation

<div class="kb-summary">
CloudIQ: Capacity Forecasting and Pool Utilisation reference covering Capacity Forecasting, Pool and Volume Utilisation, Threshold Alerts for Capacity, Common Capacity Issues.

*Applies to: CloudIQ*
</div>
![CloudIQ: Capacity Forecasting and Pool Utilisation](../../../../../assets/storage-dell-cloudiq-operations-capacity.svg)

## Before you begin

- **Access:** a Dell AIOps (CloudIQ) account with the Admin or Standard role, which every user needs to sign in. Webhooks and REST API keys on the **Integrations** page also need the DevOps role (Dell white paper H15691)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Threshold Alerts for Capacity

CloudIQ doesn't have capacity threshold settings to configure. It predicts when pools, clusters, file systems, appliances and subscriptions will run out of space and shows them on the **Capacity Approaching Full** tile as: Imminent (within 24 hours), Full, Within a week, Within a month or Within a quarter (Dell white paper H15691). Imminent is supported for Unity XT, PowerFlex, PowerVault ME, PowerMax/VMAX, PowerStore, PowerScale and VxRail.

Capacity problems also show as health issues, so users who subscribe to health change notifications in **Admin > Settings > Notifications** hear about them. If your team wants its own levels (for example act at 75% used), record them as team policy and check the tile in the daily review; CloudIQ won't alert on them.

## Common Capacity Issues

| Issue | Likely Cause | Fix |
|---|---|---|
| Forecast shows N/A | Less than 7 days of data | Wait for more telemetry to accumulate |
| Days until full wildly inaccurate | Bulk migration skewing trend | Use 90-day view to smooth out spikes |
| Used capacity not matching array UI | Data reduction ratio difference | CloudIQ shows logical used; check raw vs logical |
| New pool not showing | System telemetry not yet pushed | Check SRS connectivity and wait 1 collection cycle |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [CloudIQ: Alert Types, Severity, and Notification Configuration](alerts.md)
- [Dell CloudIQ Backup and Restore](backup-restore.md)
- [Dell CloudIQ CLI Reference](cli-reference.md)
- [CloudIQ — Operations](index.md)
- [CloudIQ — Architecture](../../architecture/)
- [CloudIQ — Initial Setup](../../deploy/)
- [CloudIQ — Security](../../security/)
- [CloudIQ — Troubleshooting](../../troubleshooting/)
