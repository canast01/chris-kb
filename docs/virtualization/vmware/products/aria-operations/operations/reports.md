---
description: "Aria Operations reports: templates, views, PDF and CSV output, schedules and generated reports, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware

---
# Aria Operations — Reports

<div class="kb-summary">
Reports in VMware Aria Operations 8.18: report templates built from views and dashboards, generated as PDF or CSV, run on demand or on a schedule, and found under Generated Reports.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    V["Views and<br/>dashboards"] --> T["Report template"] --> R["Run now or<br/>schedule"] --> G["Generated Reports<br/>(PDF, CSV)"]
```

## Steps

1. **Operations > Reports**: pick a predefined template or create one from views and dashboards.
2. Choose the output format (PDF or CSV).
3. Run it for an object, or schedule it, with optional email delivery.
4. Find results under **Generated Reports**.

## Verify

- Scheduled reports arrive on time and show the expected objects

---

## See also

- [Alert Management](alert-management.md)
- [Aria Operations: Alert Definitions and Policies](alerts.md)
- [Aria Operations Backup & Restore](backup-restore.md)
- [Aria Operations — Operations](index.md)
- [Aria Operations — Architecture](../../architecture/)
- [Aria Operations — Deploy](../../deploy/)
- [Aria Operations — Security](../../security/)
- [Aria Operations — Troubleshooting](../../troubleshooting/)
