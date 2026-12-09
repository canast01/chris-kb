---
tags:
  - dell
  - operations
description: "Dell VPLEX health checks: a daily routine of read-only VPlexcli commands (health-check, cluster status, validate-system-configuration, rebuild status, connectivity) from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Health Checks

<div class="kb-summary">
Read-only health checks for Dell VPLEX using commands from Dell's GeoSynchrony 6.2 SP2 CLI guide: health-check, cluster status, validate-system-configuration, rebuild status, back-end and WAN connectivity, and Cluster Witness.

*Applies to: VPLEX*
</div>

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). They
weren't run on a real system. Run them at the `VPlexcli:/>` prompt; see [CLI Reference](cli-reference.md) for how to
log in. Everything on this page only shows information.

## Run This Routine

Connect to the management server (VS2) or MMCS-A (VS6) as described in the CLI guide, start the CLI, and run these commands at the `VPlexcli:/>` prompt:

```bash
ssh service@<management-server>
vplexcli
```

```text
VPlexcli:/> health-check
VPlexcli:/> cluster status
VPlexcli:/> validate-system-configuration
VPlexcli:/> rebuild status
VPlexcli:/> connectivity validate-be
VPlexcli:/> ds summary
VPlexcli:/> consistency-group summary
VPlexcli:/> ll /cluster-witness
```

Skip `ds summary` and the Cluster Witness check on a VPLEX Local. A blank or failed result isn't a pass: check it in
Unisphere for VPLEX too.

## Daily Checks

![Daily Checks](../../../../../assets/storage-dell-vplex-hc-daily-checks.svg)

| Check | Command | Healthy result |
|---|---|---|
| Overall health | `health-check` | No errors. `--full` runs every check |
| Clusters | `cluster status` | Health state **ok**; operational status **ok** |
| Configuration | `validate-system-configuration` | Cache mirroring, logging volume, meta-volume and back-end checks all **ok** |
| Rebuilds | `rebuild status` | No active rebuilds you didn't expect |
| Back-end paths | `connectivity validate-be` | No dead or unreachable storage volumes; each has 2 or more paths. `-d` gives details |
| WAN (Metro) | `connectivity validate-wan-com` | Expected connectivity on every port group |
| Distributed devices (Metro) | `ds summary` | No unhealthy or suspended devices |
| Consistency groups | `consistency-group summary` | No suspended groups |

## Health Check

![Health Check](../../../../../assets/storage-dell-vplex-hc-health-check.svg)

`health-check` gives a high-level view by default (`-m`). It combines `version`, `cluster status`,
`cluster summary`, `connectivity validate-be`, `connectivity validate-wan-com`, `ds summary`,
`export storage-view summary`, `virtual-volume summary`, `storage-volume summary` and a listing of the system
volumes. Options from the guide run one area at a time: `--configuration`, `--back-end`, `--front-end`, `--cache`,
`--consistency-group`, `--wan`, `--cluster_witness`, and `--limits` (configuration limits).

## Cluster Status

![Cluster Status](../../../../../assets/storage-dell-vplex-hc-cluster-status.svg)

Values Dell's guide gives for `cluster status`:

| Field | Values that need a look |
|---|---|
| Health state | degraded, minor failure (for example unreachable storage volumes), major failure, critical failure, unknown |
| Operational status | cluster departure, degraded, device out of date, expelled, suspended exports, transitioning |
| Health indications | Explains any health state other than **ok** |
| local-com | warning, error, fail |

**suspended exports** can mean VPLEX is waiting for you to confirm that I/O should resume, after a link failure or
the loss of a director. Find out why before you resume anything; see [Procedures](procedures.md).

## Director Health

![Director Health](../../../../../assets/storage-dell-vplex-hc-director-health.svg)

```text
VPlexcli:/> ll /engines/*/directors
VPlexcli:/> director uptime
VPlexcli:/> version -a
```

Each director should be present and running, with the same software version as the others.

## Pre-Change Checklist

- [ ] `health-check` and `cluster status` are clean, and you saved the output
- [ ] `validate-system-configuration` reports no errors
- [ ] `rebuild status` shows no active rebuilds
- [ ] For a Metro: WAN connectivity and Cluster Witness are healthy

## Verify

- Every command in [Run This Routine](#run-this-routine) gives a healthy result
- Unisphere for VPLEX shows no unexpected alerts
- Hosts have all their paths to their VPLEX volumes

---

## See also

- [Vplex — Procedures](../procedures/)
- [Vplex — CLI Reference](../cli-reference/)
- [Vplex — Common Issues](../../troubleshooting/common-issues/)
