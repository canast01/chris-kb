---
description: "Aria Operations dashboards: predefined dashboards, widgets, views, creating and sharing dashboards, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware

---
# Aria Operations — Dashboards

<div class="kb-summary">
Dashboards in VMware Aria Operations 8.18: predefined dashboards for common tasks, custom dashboards built from widgets and views, and sharing them with users and groups.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_v: "Views"
n_w: "Widgets"
n_d: "Dashboard"
n_s: "Share with\ngroups"
n_v -> n_w
n_w -> n_d
n_d -> n_s
```

## Using Dashboards

- **Operations > Dashboards** lists the predefined dashboards (the guide has a chapter describing them) and your own.
- A dashboard is made of **widgets**; many widgets show a **view** (a list, trend, distribution or summary of data).
- Create a dashboard, add widgets, link widgets so selecting an object in one updates the others, then save it.
- Share dashboards with user groups, or export them to move between systems (`ops-cli dashboard export` also works).

## Verify

- The dashboard shows data for the intended objects, and the groups it's shared with can open it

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
