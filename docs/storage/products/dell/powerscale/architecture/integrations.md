---
tags:
  - architecture
  - dell
description: "Dell PowerScale integrations: AD and LDAP, NDMP backup, SyncIQ, CloudPools, the OneFS Platform API and Secure Connect Gateway, from Dell's OneFS 9.13 guides."
---
# PowerScale — Integrations

<div class="kb-summary">
How Dell PowerScale connects to other systems, based on Dell's OneFS 9.13 guides: Active Directory and LDAP, backup applications over NDMP, SyncIQ to another cluster, CloudPools to cloud storage, the Platform API, and Dell support through Secure Connect Gateway.

*Applies to: PowerScale (Isilon) 9.x*
</div>

![PowerScale — Integrations](../../../../../assets/storage-dell-powerscale-architecture-integrations.svg)

## Before you begin

<!-- b1-ps -->
Facts come from Dell's **PowerScale OneFS 9.13 CLI Administration Guide** and **Command Reference**. Earlier versions of
this page gave VMware tuning advice, backup product features and API examples that we couldn't check, so they've been
removed. Use each vendor's PowerScale documentation for their side of an integration.

## Directory Services

Each access zone has its own authentication providers: Active Directory, LDAP, NIS and local. See
[Authentication](../security/authentication.md).

```text
isi auth status
isi auth ads list
isi auth ldap list
```

## Backup Applications (NDMP)

Backup applications (DMAs) connect to the cluster over NDMP. Dell's guide shows the NDMP service on port 10000.

```text
isi ndmp settings global view
isi ndmp sessions list
```

Set up the backup side with your backup vendor's PowerScale instructions.

## SyncIQ and SmartSync

SyncIQ replicates directories to another PowerScale cluster; see [Backup and Restore](../operations/backup-restore.md).
SmartSync (data mover) needs a SyncIQ license and inbound TCP port 7722.

## CloudPools

CloudPools archives data to cloud storage, using SmartPools policies. List cloud accounts with
`isi cloud accounts list`. CloudPools needs a license.

## Platform API

The OneFS Platform API can do most of what the CLI does, such as managing NFS exports, SMB shares and authentication.
API access needs the login privilege for the API in the user's role. Use Dell's OneFS API reference for your version.

## Dell Support

Clusters connect to Dell support through Secure Connect Gateway. See Dell's guide for setup.

## Verify

- Each integration has an owner, and uses a dedicated account with the smallest role that works

---

## See also

- [Powerscale — How It Works](../how-it-works/)
- [Powerscale — Design Standards](../design-standards/)
