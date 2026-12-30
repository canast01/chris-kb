---
tags:
  - architecture
  - veeam
description: "What Veeam Backup & Replication connects to: hypervisors, storage snapshots, object storage and monitoring."
---
# Veeam — Integrations

<div class="kb-summary">
What can Veeam connect to, and what do you need to know first?

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: down

s: "vSphere, Hyper-V,\nfile servers"
a: "Storage system:\nsnapshot"
v: "Veeam server\nand proxies"
r: "Backup repository"
o: "Object storage:\nlocked copy"

s -> v: read changed blocks
a -> v: read from a snapshot
v -> r: first copy
r -> o: second copy
```

## What it connects to

| Connects to | How | Good to know |
|---|---|---|
| VMware vSphere | vCenter account | Reads only changed blocks (CBT) after the first backup |
| Microsoft Hyper-V | Hyper-V host, cluster or SCVMM | Uses Hyper-V's own change tracking (RCT) |
| Storage systems | Built in, or [with a plug-in](https://helpcenter.veeam.com/docs/vbr/userguide/storage_setup.html) | See the next table |
| Object storage | [Object storage repository](https://helpcenter.veeam.com/docs/vbr/userguide/object_storage_repository.html) | Amazon S3, Azure Blob, Google Cloud, S3 compatible and others |
| Veeam ONE | Reads from the Veeam server | Alerts and reports |
| ServiceNow and others | Your own script, or the REST API | For example: open an incident when a job fails |

## Storage snapshots

Veeam can read the data from a snapshot on the storage system. The VM's own snapshot is then open for a shorter time.

| Storage | What you need |
|---|---|
| Dell Unity, HPE Alletra, HPE Primera | [Built in](https://helpcenter.veeam.com/docs/vbr/userguide/system_requirements_storage_systems.html?ver=13) |
| Dell PowerMax, Dell PowerStore, Hitachi VSP, IBM FlashSystem | [Install the plug-in](https://helpcenter.veeam.com/docs/vbr/userguide/storage_prerequisites.html) from the storage maker |

For another system, check those two lists. They also show the supported versions.

**A snapshot on the storage system isn't a backup.** If the system fails, the snapshot is gone too.

## Object storage

| Storage | Account | To lock the backups |
|---|---|---|
| Amazon S3 | Access key | Object Lock **and** versioning on the bucket |
| Azure Blob | Storage account | See below |
| Google Cloud | [HMAC key](https://helpcenter.veeam.com/docs/vbr/userguide/cloud_credentials_google.html), **not** a JSON key file | Object Lock and versioning |

**Azure is easy to get wrong.** Veeam wants [these settings](https://helpcenter.veeam.com/docs/vbr/userguide/os_azure_limitations.html?ver=13):

- Storage account: turn **on** versioning for blobs
- Storage account: leave version-level immutability **off**
- Container: turn **on** version-level immutability
- Container: set **no** default retention

You can lock backups for [1 to 999 days](https://helpcenter.veeam.com/docs/vbr/userguide/os_immutability_limitations.html). **Nobody can delete them earlier**, so start with a short time and check the cost.

## Before you connect something

1. Make a separate account for Veeam. Don't use a personal account or a domain admin
2. Give it only the rights in Veeam's guide
3. Keep the account for object storage away from the normal admins. An attacker with that account can do a lot of damage
4. Run a test backup **and a test restore**

## Next

- [Design Standards](../design-standards/index.md)
