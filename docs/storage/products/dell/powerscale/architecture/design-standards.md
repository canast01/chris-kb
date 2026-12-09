---
tags:
  - architecture
  - dell
description: "Dell PowerScale design standards: node minimums, suggested protection, SmartConnect, naming conventions and a build checklist, with sizing facts from Dell's OneFS 9.13 guide."
---
# PowerScale — Standards

<div class="kb-summary">
Design standards for Dell PowerScale clusters: sizing facts from Dell's OneFS 9.13 guide (minimum nodes, suggested protection, node pools), naming conventions, and a build baseline and checklist to agree before handover.

*Applies to: PowerScale (Isilon) 9.x*
</div>

![PowerScale — Standards](../../../../../assets/storage-dell-powerscale-architecture-design-standards.svg)

## Sizing Facts From Dell's Guide

<!-- b1-ps -->
| Topic | From Dell's PowerScale OneFS 9.13 CLI Administration Guide |
|---|---|
| Minimum cluster | Three nodes for F200, F210, F600, F710 and F900; four for Generation 6 and PowerScale Archive and Hybrid |
| Growth | One node at a time, up to 252 nodes |
| Node pools | At least three compatible nodes per pool |
| Protection | OneFS sets a suggested protection level per pool (for example N+2:1). Dell recommends at least that level |

Capacity headroom, SyncIQ bandwidth and snapshot retention depend on your workload and recovery targets: size them with
Dell or your partner, and record the decisions.

## Naming Conventions

| Object | Convention | Example |
|---|---|---|
| Cluster name | `<site>-ps-<number>` | `lon-ps-01` |
| Access zone | `<business-unit>-zone` | `media-zone`, `hdfs-zone` |
| IP pool | `<zone>-pool-<number>` | `media-zone-pool-01` |
| SmartConnect zone DNS name | `<zone>.<site>.storage.example.com` | `media.lon.storage.example.com` |
| NFS export path | `/ifs/<env>/<bu>/<project>` | `/ifs/prod/media/editorial` |
| SMB share name | `<bu>_<project>` | `media_editorial` |
| SyncIQ policy name | `<src-path-slug>-to-<dst-cluster>` | `editorial-to-ams-ps-01` |
| Snapshot policy name | `<path-slug>-snap-<frequency>` | `editorial-snap-daily` |
| Quota path | Matches NFS export path | `/ifs/prod/media/editorial` |

## Build Baseline

Agree these before a cluster or access zone goes into production:

- **OneFS version:** supported for your nodes, from Dell's compatibility guide and release notes.
- **Protection:** at least the suggested protection on every pool (`isi storagepool list`).
- **SmartConnect:** DNS delegation tested; connection policy chosen for the workload.
- **Authentication:** providers joined and tested in each access zone.
- **Quotas, snapshots and SyncIQ:** set for every production path, with owners and recovery targets.
- **Monitoring:** alerts reach the team and Dell support; NTP is synchronized.
- **Security:** settings from Dell's Security Configuration Guide applied; see [Hardening](../security/hardening.md).

## Configuration Checklist

- [ ] Cluster recorded in the CMDB with serial numbers, site and owning team
- [ ] `isi status` shows every node healthy, and `isi storagepool health` is clean
- [ ] Access zones, IP pools and SmartConnect names created and resolving
- [ ] Authentication tested in each zone (`isi auth status`)
- [ ] NFS exports and SMB shares give access only to the approved clients and users
- [ ] Quotas applied, and hard limits tested
- [ ] SyncIQ policies' first runs succeeded (`isi sync reports list`)
- [ ] A file restored from a snapshot under `/ifs/.snapshot`
- [ ] Firewall rules match the [ports page](ports.md)

---

## See also

- [Powerscale — How It Works](../how-it-works/)
- [Powerscale — Integrations](../integrations/)
- [Powerscale — Deploy](../../deploy/)
