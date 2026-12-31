---
tags:
  - architecture
  - netapp
description: "How SnapMirror works with SnapCenter, SVM recovery, active sync, cloud storage and the REST API."
---
# SnapMirror — Integrations

<div class="kb-summary">
How SnapMirror works with SnapCenter, SVM recovery, active sync, cloud storage and the REST API.

*Applies to: SnapMirror*
</div>
![SnapMirror — Integrations](../../../../../assets/storage-netapp-snapmirror-architecture-integrations.svg)

## SnapCenter Orchestration

SnapCenter can start SnapMirror updates after it makes application-consistent backups.
Supported features depend on the plug-in, so check the [SnapCenter](../../../snapcenter/)
section. Don't assume it can handle DR failover and failback.

## SVM disaster recovery

SVM replication can copy volumes and some settings. Check what your configuration copies,
then follow [Storage VM Recovery](../../operations/svm-dr/).
Check with NetApp and Superna before you use another tool to automate failover.

## Active sync

Active sync protects consistency groups. Automatic failover needs a working Mediator and a
supported host setup. NAS support starts in ONTAP 9.19.1. See
[Active Sync](../../operations/active-sync/) and NetApp's
[requirements](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/prerequisites-reference.html).

## Cloud

- **Cloud Volumes ONTAP:** check both versions in NetApp's
  [version table](https://docs.netapp.com/us-en/ontap/data-protection/compatible-ontap-versions-snapmirror-concept.html).
- **Object storage:** see [SnapMirror Cloud](https://docs.netapp.com/us-en/ontap/data-protection/cloud-backup-with-snapmirror-task.html).
  Its APIs are generally limited to backup partners. See also [Cloud and S3](../../operations/object-storage/).

## REST API

| Request | What it does |
|---|---|
| `GET /api/snapmirror/relationships` | Lists relationships. Run it on the destination cluster |
| `POST /api/snapmirror/relationships/<uuid>/transfers` | Starts an initialize or update, or a restore for a restore relationship |
| `PATCH /api/snapmirror/relationships/<uuid>` | **Changes** a relationship. It can start a break or a resync |

Setting the state to `snapmirrored` on a broken async relationship **starts a resync**. It
isn't a normal update. See the
[REST API warning](../../operations/cli-reference/#rest-api).

---

## See also

- [Snapmirror — How It Works](../how-it-works/)
- [Snapmirror — Design Standards](../design-standards/)
