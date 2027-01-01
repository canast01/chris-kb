---
tags:
  - veeam
  - netapp
  - ontap
  - snapvault
  - backup
  - data-protection
  - runbook
description: "How to back up VMware VMs with Veeam from the SnapVault copy on a second NetApp ONTAP system, so that the production storage has less work."
---
# Veeam Backup with ONTAP SnapVault Integration

<div class="kb-summary">
How to let Veeam read VM backups from the SnapVault copy on a second ONTAP system, so that the production storage has less work. With limits, setup, a restore test and a safe way back.

*Applies to: Veeam Backup & Replication 13.x · VMware vSphere · NetApp ONTAP 9*
</div>

## How It Works

```d2
direction: down
vm: "VMs on the first ONTAP system"
vault: "Snapshot copy on the second ONTAP system\nkept for the days you set"
proxy: "Veeam proxy"
repo: "Veeam repository\nsecond copy, for restores"
vm -> vault: "SnapVault copies the snapshot"
vault -> proxy: "reads the VM data here"
proxy -> repo: "writes the backup"
```

1. Veeam takes a short VMware snapshot of the VMs.
2. ONTAP takes a storage snapshot of the volume, and the VMware snapshot is removed.
3. ONTAP copies the storage snapshot to the second system.
4. Veeam reads the data from the **second** system and writes it to its repository.
5. The snapshot stays on the second system for the number of days that you set.

You get two copies: the snapshot on the second ONTAP system and the backup in the Veeam repository.

## Before you begin

Check these limits first. Each one can make the job fail:

- **One relationship per volume:** Veeam doesn't support a source volume with several SnapMirror or SnapVault relationships
- **Different names:** the SVMs and volumes must have different names on the two systems
- **Mount path:** the NFS volume on the second system needs a junction path. Without it, Veeam says `Cannot find snapshot replication relationships`
- **Snapshot folder:** `.snapshot` must be visible in the NFS volumes
- **Not supported as the second copy:** MetroCluster, SVM-DR, synchronous SnapMirror and SnapMirror active sync
- **No SnapLock** on these volumes
- **ONTAPI (ZAPI):** the built-in integration needs it. Before an ONTAP upgrade, check that your version still has it
- **Licences:** check the Veeam edition and the ONTAP licences with both vendors
- **Peering:** the two clusters and SVMs are already peered. See [SnapMirror: procedures](../products/netapp/snapmirror/operations/procedures.md)

Use an ONTAP account of its own for Veeam, with only the [rights that Veeam lists](https://helpcenter.veeam.com/docs/vbr/userguide/netapp_ontap_permissions.html). Don't use `admin`.

---

## Step 1: Make the SnapVault Relationship

Run these on the **destination** cluster:

```text
volume create -vserver svm_vault -volume ds01_vault -aggregate aggr1 -size 20TB -type DP

snapmirror create -source-path svm_vmware:nfs_ds01 -destination-path svm_vault:ds01_vault -type XDP -policy XDPDefault
snapmirror initialize -destination-path svm_vault:ds01_vault
```

The first copy can take hours. Wait until the state is `Snapmirrored`:

```text
snapmirror show -destination-path svm_vault:ds01_vault -fields state,status,healthy,lag-time
```

Then give the volume its mount path:

```text
volume mount -vserver svm_vault -volume ds01_vault -junction-path /ds01_vault
volume show -vserver svm_vault -volume ds01_vault -fields type,junction-path
```

There's no schedule here, because Veeam starts the copy when the job runs.

## Step 2: Add Both Systems to Veeam

1. Open **Storage Infrastructure** and select **Add Storage**.
2. Select **NetApp**, then **Data ONTAP**.
3. Enter the name of the **first** system. Select **Block or file storage for VMware vSphere**.
4. Select the account for Veeam.
5. Select the protocol and the backup proxies that can reach the storage.
6. Do the same for the **second** system.

Veeam reads the volumes and relationships from both. To do that again after a change:

```powershell
Get-NetAppHost                                              # both systems must be in the list
Sync-NetAppHost -Host (Get-NetAppHost -Name "ontap-b")      # gives no message if it fails
```

`Sync-NetAppHost` doesn't tell you about a failure. Look at the volumes in the console afterwards.

## Step 3: Set Up the Job

In a new or existing VMware backup job:

1. **Storage:** choose a proxy that you selected in step 2, a repository and the retention.
2. **Storage → Advanced → Integration:** keep **Enable backup from storage snapshots** on.
3. Decide what happens when a snapshot fails:

    | Setting | Effect |
    |---|---|
    | Failover to primary storage snapshot | Reads from the production storage. The backup works, with more load there |
    | Failover to standard backup | Makes a normal backup without a storage snapshot |

    With both off, the VMs are **not backed up** when the snapshot fails.

4. **Storage:** select **Configure secondary destinations for this job**.
5. **Secondary Target:** add NetApp SnapVault. Set the number of days, and select **Use as the data source**.

Veeam removes its own old snapshots on the second system. ONTAP allows only a [limited number of snapshots](../products/netapp/ontap/index.md) in a volume, so don't keep more than you need.

## Step 4: Run and Check

```powershell
$job = Get-VBRJob -Name "VMware from SnapVault"
Start-VBRJob -Job $job
```

Then check both copies:

- **Veeam:** open the job session. It must say that the data was read from the storage snapshot on the second system
- **ONTAP, second system:** the new snapshot is there

```text
volume snapshot show -vserver svm_vault -volume ds01_vault
```

## Step 5: Test a Restore

A backup that you haven't restored isn't proven. This starts a copy of the VM with its **network off**, so it can't disturb the real one:

```powershell
$point = Get-VBRRestorePoint -Name "app01" | Sort-Object CreationTime -Descending | Select-Object -First 1
$esx   = Get-VBRServer -Name "esx-test01.example.com"

$ir = Start-VBRInstantRecovery -RestorePoint $point -VMName "app01-RESTORE-TEST" -Server $esx -PowerUp -Reason "Restore test"
```

Don't add `-NICsEnabled`: it connects the network. Open the VM's console and check that the system and the app start. Then remove the test copy:

```powershell
Stop-VBRInstantRecovery -InstantRecovery $ir
```

Write down how long it took. That's your real recovery time. Test a restore from the snapshot on the second system too, in the Veeam console.

---

## If Something Goes Wrong

| What you see | Check |
|---|---|
| `Cannot find snapshot replication relationships` | Is the volume on the second system mounted? Rescan the storage and run the job again |
| The job reads from the production storage | Is the failover setting on? Look for the first warning in the session |
| Normal backup without a storage snapshot | Is the proxy in the storage system's own list of proxies? |
| `aggregate … is not in aggr-list of Vserver` | You added an SVM and not the cluster. Add the aggregate to the SVM's list |

!!! danger "Don't run SnapMirror commands just to clear an error"
    `break`, `resync`, `delete` and `release` can leave you without a good second copy. Find the cause first. See the [SnapMirror procedures](../products/netapp/snapmirror/operations/procedures.md).

## Go Back

Clear **Configure secondary destinations for this job** in the job. Veeam then reads from the production storage again. Run the job once and check the result. Keep the SnapVault relationship and its snapshots until you've decided about them.

## See also

- [Veeam: architecture](../../backup/products/veeam/architecture/index.md)
- [Veeam PowerShell cheat sheet](../../reference/cheat-sheets/veeam-powershell.md)
- [Backup from secondary storage (Veeam)](https://helpcenter.veeam.com/docs/vbr/userguide/storage_secondary_backup_perform.html)
- [Limits for NetApp ONTAP (Veeam)](https://helpcenter.veeam.com/docs/vbr/userguide/storage_limitations_netapp.html)
