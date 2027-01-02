---
description: "Dell InsightIQ operations: routine checks, Dell's maintenance scripts, showupg for upgrades and datastore care, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
  - operations

---
# Dell InsightIQ — Operations

<div class="kb-summary">
Running Dell InsightIQ 6.4 day to day: routine checks, the maintenance scripts Dell ships in /usr/share/storagemonitoring/scripts, checking upgrades with showupg, and protecting the datastore. Feature use (dashboards, reports) is in Dell's InsightIQ Administration Guide.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Before you begin

<!-- b1-iiq -->
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system. Sign in to the host over SSH as the guide describes for each task. Dashboards, reports and alerts are
covered in Dell's **InsightIQ Administration Guide**, which we haven't reviewed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Web interface\nloads on 8000"
n_b: "Every cluster\ncollecting"
n_c: "Datastore\nfree space"
n_d: "Alerts and\nemail work"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Routine Checks

1. The web interface loads at `https://<address>:8000/insightiqui/login`.
2. Every monitored cluster shows as connected and collecting. If one fails after working before, check whether the
   insightiq user's password on the cluster has expired.
3. The datastore has free space for the growth you expect.
4. Email alerts reach the team, if configured.

## Maintenance Scripts

Dell ships these in `/usr/share/storagemonitoring/scripts`:

| Script | What it does |
|---|---|
| `log_collection.sh` | Bundles InsightIQ logs into a tar file |
| `restart.sh` | Restarts one or all InsightIQ containers |
| `system_shutdown.sh` | Shuts down InsightIQ and the OS gracefully |
| `system_startup.sh` | Starts InsightIQ gracefully |
| `uninstall-iiq.sh` | Uninstalls InsightIQ **and all collected data** |
| `check_ip_conflict.sh`, `check_ip_conflict_ova.sh` | Check for IP address conflicts |
| `update_iiq_network.sh`, `update_iiq_network_ova.sh` | Apply new network settings |

Usage is in the Maintenance chapter of the Administration Guide.

## Upgrades

Follow [Lifecycle](../lifecycle/index.md). During an upgrade, `showupg --status` shows progress and `showupg --log` the
log.

## Datastore Care

If the datastore is an NFS export on a PowerScale cluster, Dell's guide says InsightIQ 6.4 **can't keep running through a
DR failover** of that cluster, and its export path and IP can't be changed after deployment. Plan for that.

## Verify

- The routine checks pass
- Log collection works before you need it for a case

---

## See also

- [Architecture](../architecture/)
- [Capacity](../capacity/)
- [Cli Reference](../cli-reference/)
- [Deploy](../deploy/)
- [Design Standards](../architecture/design-standards.md)
- [Integration](../architecture/integrations.md)
- [Learning Path](../learning-path/)
- [Lifecycle](../lifecycle/)
- [Performance](../performance/)
- [Reports](../reports/)
- [Scripts](../scripts/)
- [Security](../security/)
- [Troubleshooting](../troubleshooting/)
- [Vendor Support](../vendor-support/)
- [Workloads](../workloads/)
- [InsightIQ — Overview](../)
