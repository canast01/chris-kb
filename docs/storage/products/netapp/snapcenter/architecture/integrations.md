---
tags:
  - architecture
  - netapp
description: "What to check when you connect SnapCenter to ONTAP, applications and other tools."
---
# SnapCenter — Integrations

<div class="kb-summary">
What to check when you connect SnapCenter to ONTAP, applications and other tools.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — Integrations](../../../../../assets/storage-netapp-snapcenter-architecture-integrations.svg)

## ONTAP Storage Systems

Add connections for **both the source and destination** if you copy snapshots to secondary
storage. Each storage system needs a unique name. Wait until no plug-ins are being installed
before you add one. Follow [NetApp's steps](https://docs.netapp.com/us-en/snapcenter/install/task_add_storage_systems.html),
and use the [ONTAP permissions](../../security/access-control/#ontap-permissions) for your setup.

SnapCenter can use different ONTAP APIs depending on the storage system and version, so
check with NetApp before you turn one off.

## VMware

The VMware plug-in has its own installation, upgrade, backup and API guides. Check which
SnapCenter, vCenter and ONTAP versions work together. Don't use the main server's upgrade
steps for it.

## SQL Server

The plug-in uses **VDI** and needs **sysadmin** rights. After you restore an Availability
Group database, you may need to add it back to the group. See
[NetApp's restore overview](https://docs.netapp.com/us-en/snapcenter/protect-scsql/reference_restore_sql_server_resources.html).

## Oracle

Check that you have the archive logs you need. SnapCenter **doesn't restore the SPFILE or
password file**, so back them up separately. See the
[Oracle restore notes](../../operations/backup-restore/#oracle-database-restore).

## Sign-in, alerts and APIs

- **Sign-in:** see [Authentication](../../security/authentication/).
- **Alerts:** test that they reach someone, and include missing and unknown jobs.
- **REST API:** use the paths on your own server's Swagger page. See the
  [REST API notes](../../operations/cli-reference/#rest-api).

---

## See also

- [Snapcenter — How It Works](../how-it-works/)
- [Snapcenter — Design Standards](../design-standards/)
