---
description: "Aria Operations health monitoring: cluster status, administrative alerts, cloud proxy health and object health, risk and efficiency, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware

---
# Aria Operations — Health Monitoring

<div class="kb-summary">
Monitoring the health of VMware Aria Operations itself and what it watches: cluster and node status, administrative alerts, cloud proxy health, and the health, risk and efficiency badges on monitored objects.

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
n_a: "Cluster and nodes\n(admin UI)"
n_b: "Administrative alerts"
n_c: "Cloud proxy health"
n_d: "Object health,\nrisk, efficiency"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Aria Operations Itself

- Cluster and node status in `https://<primary-node>/admin`.
- **Operations > Alerts > Administrative Alerts** for problems with the product, such as low space in `/storage/log`.
- **Administration > Cloud Proxies** for proxy status; `cprc-cli -s` on the proxy for detail.

## Monitored Objects

Alerts are grouped by their impact on **health** (problems now), **risk** (problems likely later) and **efficiency**
(waste). Object summary pages and the Troubleshooting Workbench show these with related alerts and metrics.

## Verify

- No administrative alerts, all proxies up, and critical health alerts are being worked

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
