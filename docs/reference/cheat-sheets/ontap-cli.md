---
tags:
  - reference
  - storage
  - netapp
  - ontap
description: "ONTAP commands for health, SVMs, volumes, disks, network, SnapMirror, NFS, iSCSI and FC."
---
# ONTAP CLI Cheat Sheet

<div class="kb-summary">
Commands for the ONTAP command line. The first tables only read. Changes are in the last table.

*Applies to: NetApp ONTAP 9*
</div>

## Health

| Command | What it shows |
|---|---|
| `cluster show` | Nodes: healthy and allowed to vote? |
| `system node show` | Model, uptime and state of each node |
| `storage failover show` | Can each node take over its partner? |
| `system health alert show` | Alerts |
| `event log show -severity ERROR -time >1d` | Errors of the last day |
| `storage disk show -broken` | Failed disks |
| `storage aggregate show-space` | Space in the local tiers (aggregates) |

## Volumes and protocols

| Command | What it shows |
|---|---|
| `vserver show` | SVMs |
| `volume show -vserver svm1` | Volumes of one SVM |
| `volume snapshot show -vserver svm1 -volume vol1` | Snapshots of a volume |
| `vserver nfs show -vserver svm1` | NFS |
| `vserver cifs show -vserver svm1` | SMB |
| `vserver iscsi show -vserver svm1` | iSCSI |
| `vserver fcp show -vserver svm1` | Fibre Channel |
| `lun show -vserver svm1` | LUNs |
| `lun mapping show -vserver svm1` | Which hosts get which LUN |

## Network and replication

| Command | What it shows |
|---|---|
| `network interface show` | LIFs. Is each one on its home port? |
| `network port show` | Ports |
| `network route show` | Routes |
| `snapmirror show` | Replication: state, health and lag. Run it on the destination |

## Change something

| Command | What it does |
|---|---|
| `volume create -vserver svm1 -volume vol1 -aggregate aggr1 -size 100g -junction-path /vol1` | Makes a volume and mounts it |
| `volume size -vserver svm1 -volume vol1 -new-size +50g` | Makes a volume 50 GB bigger |
| `volume snapshot create -vserver svm1 -volume vol1 -snapshot before-change` | Takes a snapshot |
| `network interface revert -vserver svm1 -lif lif1` | Moves a LIF back to its home port |
| `snapmirror update -destination-path svm2:vol1` | Starts a replication now |
| `autosupport invoke -node * -type all -message "test"` | Sends a report to NetApp |

!!! danger "These can destroy data"
    - `volume snapshot restore` puts the whole volume back. **Everything written after the snapshot is lost**
    - `snapmirror initialize` and `snapmirror resync` can overwrite the destination
    - `snapmirror break` makes the destination writable. `snapmirror delete` ends the protection

    Use the [SnapMirror steps](../../storage/products/netapp/snapmirror/operations/procedures.md) for these.

## See also

- [Procedures](../../storage/products/netapp/ontap/operations/procedures.md)
- [Command reference](../../storage/products/netapp/ontap/operations/cli-reference.md)
- [Health checks](../../storage/products/netapp/ontap/operations/health-checks.md)
