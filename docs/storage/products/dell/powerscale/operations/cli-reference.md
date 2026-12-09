---
tags:
  - dell
  - operations
description: "Dell PowerScale OneFS isi CLI reference: status, nodes, drives, pools, quotas, NFS, SMB, network, zones, auth, snapshots, SyncIQ, jobs, statistics and events, from Dell's OneFS 9.13 guide."
---
# PowerScale — CLI Reference

<div class="kb-summary">
Common read-only isi commands for Dell PowerScale (OneFS 9.10 and 9.13), checked against Dell's OneFS CLI Command Reference: cluster status, nodes and drives, storage pools, quotas, NFS and SMB, networking, access zones and authentication, snapshots, SyncIQ, jobs, statistics and events.

*Applies to: PowerScale (Isilon) 9.x*
</div>

![PowerScale — CLI Reference](../../../../../assets/storage-dell-powerscale-operations-cli-reference.svg)

## Before you begin

<!-- b1-ps -->
Every command here is in Dell's **PowerScale OneFS 9.13 CLI Command Reference** (most are also in 9.10). Nothing was run
on a real cluster. Run commands as a user whose role allows them, over SSH to a node. Use
`isi <command> --help` for the full options for your version. Commands that change the cluster are marked, and need
an approved change and the [safety steps](procedures.md#before-any-powerscale-change).

## Cluster Status and Identity

```text
isi version
isi status
isi status --verbose
isi cluster identity view
isi cluster contact view
isi cluster time view
isi ntp servers list
isi license list
```

## Nodes and Drives

```text
isi devices node list
isi devices drive list --node-lnn all
isi batterystatus list
```

A healthy drive shows `[HEALTHY]` in the status column, according to Dell's administration guide.

## Storage Pools

```text
isi storagepool list
isi storagepool nodepools list
isi storagepool tiers list
isi storagepool health
```

## Quotas

```text
isi quota quotas list
isi quota quotas list --exceeded
isi quota quotas view --path <path> --type directory
isi quota reports list
```

Creating a quota changes the cluster: `isi quota quotas create <path> directory --hard-threshold <size>`.

## NFS

```text
isi nfs exports list --zone <zone>
isi nfs exports view <id> --zone <zone>
isi nfs settings export view --zone <zone>
```

Creating an export changes the cluster: `isi nfs exports create <path> --zone <zone> --clients <client>`.

## SMB

```text
isi smb shares list --zone <zone>
isi smb shares view <share> --zone <zone>
isi smb sessions list
isi smb openfiles list
```

## Network

```text
isi network groupnets list
isi network subnets list
isi network pools list
isi network interfaces list
```

## Access Zones and Authentication

```text
isi zone zones list
isi zone zones view <zone>
isi auth status
isi auth ads list
isi auth ldap list
isi auth users view <user> --zone <zone>
isi auth mapping token <user> --zone <zone>
isi auth roles list
isi auth roles view <role>
isi auth id
```

## Snapshots

```text
isi snapshot settings view
isi snapshot schedules list
isi snapshot snapshots list
isi snapshot snapshots view <snapshot>
```

Creating a snapshot uses space: `isi snapshot snapshots create <path> --name <name> --expires <time>`.

## SyncIQ

```text
isi sync policies list
isi sync policies view <policy>
isi sync jobs list
isi sync reports list
isi sync target list
```

`isi sync jobs start <policy>` starts replication and **changes the target**. Read the
[backup and restore](backup-restore.md) page first.

## Jobs

```text
isi job status
isi job jobs list
isi job types list
isi job events list
isi job reports list
```

## Statistics

```text
isi statistics system
isi statistics protocol
isi statistics client
isi statistics drive
```

## Events and Alerts

```text
isi event groups list
isi event events list
isi event alerts list
isi event channels list
```

## Support Data

```text
isi diagnostics gather start
isi diagnostics gather status
isi_gather_info
```

Dell Support tells you which one to use and how to upload the results.

## Verify

- Each command runs without errors for your user
- The results match what you see in the OneFS web interface

---

## See also

- [Powerscale — Procedures](../procedures/)
- [Powerscale — Scripts](../scripts/)
- [Powerscale — Health Checks](../health-checks/)
