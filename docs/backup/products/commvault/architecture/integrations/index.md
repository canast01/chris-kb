---
tags:
  - architecture
  - commvault
description: "What Commvault connects to: vSphere, storage snapshots, Data Domain, cloud storage, Active Directory and SIEM."
---
# Commvault — Integrations

<div class="kb-summary">
What Commvault can connect to, and what each connection needs.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: down
v: "vSphere"
a: "Storage system:\nIntelliSnap"
m: "MediaAgent"
c: "CommServe"
d: "Disk, Data Domain\nor cloud"
s: "SIEM"
v -> m: "machine data"
a -> m: "from a snapshot"
c -> m: "starts jobs"
m -> d: "writes"
c -> s: "alerts and audit log"
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.


## What It Connects To

| Connects to | How | Good to know |
|---|---|---|
| VMware vSphere 7, 8 and 9 | An [access node](https://documentation.commvault.com/11.44/software/access_node_requirements_for_vmware.html) and a vCenter account | After the first backup, it reads only changed blocks |
| Storage snapshots | [IntelliSnap](https://documentation.commvault.com/11.44/software/supported_hardware_storage_arrays.html) | See the next table |
| Dell Data Domain | [DD Boost library](https://documentation.commvault.com/11.44/software/data_domain_boost_storage_library.html) | The software is built in. You don't need a plug-in |
| Cloud storage | [Cloud storage](https://documentation.commvault.com/11.44/commcell-console/supported_cloud_storage_products.html) | Amazon S3, Azure and many others |
| Active Directory | [Add the domain](https://documentation.commvault.com/11.44/software/enabling_single_sign_on_with_active_directory.html) | Give rights to AD groups, not to single people |
| Log system (SIEM) | [SIEM connector](https://documentation.commvault.com/11.44/software/siem_connector.html) | Sends alerts, audit logs and events to syslog or a webhook |

## Storage Snapshots (IntelliSnap)

| Storage | Good to know |
|---|---|
| Dell PowerMax | Uses TimeFinder SnapVX. Needs Solutions Enabler on the computers that do the work |
| Dell Unity | Needs an Enterprise license. **You can't revert** a volume to a snapshot from Commvault |
| Dell PowerScale | Needs a SnapshotIQ license. File shares only. **You can't revert** here either |
| Dell PowerStore | Fibre Channel, iSCSI and NFS |
| NetApp ONTAP | 9.11.1 to 9.19.1. Not for LUNs in a volume with SnapMirror Synchronous |

This comes from the [list for 11.44](https://documentation.commvault.com/11.44/software/supported_hardware_storage_arrays.html). Look there for **your** version before you buy or upgrade anything.

**A snapshot on the storage system isn't a backup.** Make a backup copy from the snapshot to another system.

## Data Domain

- Commvault can lock backups there with Dell's Retention Lock. The lock times on both sides must fit together. See [the rules for the times](https://documentation.commvault.com/11.44/software/enabling_worm.html)
- For a second copy on another Data Domain, plan it with the Commvault and Dell guides

## Add a Syslog Server

1. In Command Center: **Manage > Settings > Diagnostics > SIEM connector > Add connector**
2. Choose what to send: alerts, audit log, events. Each kind can go to **one** connector only
3. Make a test alert, and look for it in your log system. It can take up to 16 minutes

More: [Add a syslog connector](https://documentation.commvault.com/11.44/software/adding_siem_connector_for_syslog_server.html).

## Before You Connect Something

1. Make a separate account for each connection, with only the rights in the guide
2. Keep the cloud keys away from the normal administrators
3. Run a test backup **and a test restore**
4. Write down which MediaAgent does the work. If it's down, that connection is down

## See also

- [Design Standards](../design-standards/index.md)
- [Ports](../ports.md)
- [Hardening](../../security/hardening/index.md)
