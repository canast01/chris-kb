---
tags:
  - architecture
  - netapp
description: "How SnapCenter Server, plug-ins, its repository and ONTAP work together."
---
# SnapCenter — How It Works

<div class="kb-summary">
How SnapCenter Server, plug-ins, its repository and ONTAP work together.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — How It Works](../../../../../assets/storage-netapp-snapcenter-architecture-how-it-works.svg)

```d2
direction: down

a_schedule_starts_the_backup: "A schedule starts the backup" {shape: rectangle}
the_server_contacts_the_plug_in: "The server contacts the plug-in" {shape: rectangle}
the_plug_in_prepares_the_application: "The plug-in prepares the application" {shape: rectangle}
ontap_creates_the_snapshot: "ONTAP creates the snapshot" {shape: rectangle}
check_the_job_result: "Check the job result" {shape: rectangle}

a_schedule_starts_the_backup -> the_server_contacts_the_plug_in
the_server_contacts_the_plug_in -> the_plug_in_prepares_the_application
the_plug_in_prepares_the_application -> ontap_creates_the_snapshot
ontap_creates_the_snapshot -> check_the_job_result
```

## Overview

SnapCenter Server manages backups, restores and clones. Plug-ins work with each application,
and ONTAP stores the snapshots. How a plug-in prepares an application depends on the plug-in
and policy. Some policies also copy snapshots to secondary storage.

## Components

| Component | What it does |
|---|---|
| SnapCenter Server | Runs on **Windows or Linux**. Manages jobs, policies and access |
| MySQL repository | Stores SnapCenter's jobs, policies and settings. [Back it up](../../operations/backup-restore/#protect-the-snapcenter-repository) |
| Plug-ins | Work with each application. The SQL Server plug-in uses **VDI, not VSS** |
| ONTAP | Creates and stores the snapshots |
| VMware plug-in | Has its own installation, upgrade and API guides |

## Connections

See [Ports](../ports/). SnapCenter can use different ONTAP APIs depending on the storage
system and version. **Don't assume that 6.x always uses REST**, and check with NetApp before
you turn off an API.

## High availability (HA)

- **F5 or Network Load Balancing (NLB):** F5 supports two servers in the same location. One
  is active, and the other is on standby. NLB and MySQL HA also support only two servers.
- **In the cloud:** NetApp lists AWS and Azure load balancers.
- **Decide before you install:** you can't switch a standalone server to NLB later, or a
  standalone MySQL setup to MySQL HA.
- **During a failover:** running jobs might fail, and you may have to sign in again. If the
  two MySQL copies don't match, failover isn't automatic. **Forcing it could lose data**, so
  ask NetApp first.

Guides: [F5 and NLB](https://docs.netapp.com/us-en/snapcenter/install/concept_configure_snapcenter_servers_for_high_availabiity_using_f5.html)
and [MySQL HA](https://docs.netapp.com/us-en/snapcenter/install/concept_high_availability_for_snapcenter_mysql_repository.html).
High availability doesn't replace repository backups or a tested recovery plan.

## Server size

For the SnapCenter Server, NetApp lists a **minimum of 4 CPU cores and 8 GB of RAM** on
Windows or Linux. These are minimums, not a size for a busy system. The old limits on hosts
and jobs were removed because they couldn't be verified. See [NetApp's requirements](https://docs.netapp.com/us-en/snapcenter/install/requirements-to-install-snapcenter-server.html) for disk space.

---

## See also

- [Snapcenter — Design Standards](../design-standards/)
- [Snapcenter — Integrations](../integrations/)
- [Snapcenter — Deploy](../../deploy/)
