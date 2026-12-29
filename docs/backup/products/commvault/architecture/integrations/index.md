---
tags:
  - architecture
  - commvault
description: "What Commvault connects to: vSphere, storage snapshots, Data Domain, cloud storage, Active Directory and SIEM."
---
# Commvault — Integrations

<div class="kb-summary">
What can Commvault connect to, and what does each connection need?

*Applies to: Commvault 11.44 LTS / 11.46 Innovation*
</div>

```d2
direction: right

v: "vSphere"
a: "Storage system:\nIntelliSnap"
m: "MediaAgent:\nmoves the data"
c: "CommServe:\nruns the jobs"
d: "Disk, Data Domain\nor cloud library"
s: "SIEM"

v -> m: VM data
a -> m: from a snapshot
c -> m: starts jobs
m -> d: writes
c -> s: alerts and audit log
```

## What it connects to

| Connects to | How | Good to know |
|---|---|---|
| VMware vSphere | Virtual Server Agent on a proxy, plus a vCenter account | Reads only changed blocks (CBT) after the first backup |
| Storage snapshots | [IntelliSnap](https://documentation.commvault.com/11.40/software/supported_hardware_storage_arrays.html) | See the next table |
| Dell Data Domain | [DD Boost library](https://documentation.commvault.com/11.46/software/data_domain_boost_storage_library.html) | The software is built in. You don't need a plug-in |
| Cloud storage | [Cloud library](https://documentation.commvault.com/11.40/commcell-console/supported_cloud_storage_products.html) | Amazon S3, Azure and many others |
| Active Directory | Add the domain in Commvault | Give rights to AD groups, not to single people |
| Log system (SIEM) | [SIEM connector](https://documentation.commvault.com/11.46/software/siem_connector.html) | Sends alerts, audit logs and events to syslog or a webhook |

## Storage snapshots (IntelliSnap)

| Storage | Good to know |
|---|---|
| Dell PowerMax | Uses TimeFinder SnapVX. Needs Solutions Enabler on the computers that do the work |
| Dell Unity | Needs an Enterprise license. **You can't revert** a volume to a snapshot from Commvault |
| Dell PowerScale | Needs a SnapshotIQ license. File shares only. **You can't revert** here either |
| Dell PowerStore | Fibre Channel, iSCSI and NFS |

This comes from the [list for 11.40](https://documentation.commvault.com/11.40/software/supported_hardware_storage_arrays.html). Open the list for **your** version before you buy or upgrade anything.

**A snapshot on the storage system isn't a backup.** Make a backup copy from the snapshot to another system.

## Data Domain

- The Commvault DD Boost library needs **DDOS 7.8 or later**
- To get a second copy on another Data Domain, plan it with the Commvault and Dell guides. (An older version of this page named "AIR" for this. That is a **NetBackup** feature, not a Commvault one.)

## Add a syslog server

In Command Center: **Manage → System → SIEM connector → Add connector** ([guide](https://documentation.commvault.com/2024e/essential/adding_siem_connector_for_syslog_server.html)). Then make a test alert, and check that it arrives.

## Before you connect something

1. Make a separate account for each connection, with only the rights in the guide
2. Keep the cloud keys away from the normal admins
3. Run a test backup **and a test restore**
4. Write down which MediaAgent does the work. If it's down, that connection is down

## Next

- [Design Standards](../design-standards/index.md)
