---
tags:
  - dell
  - operations
description: "Dell PowerScale OneFS procedures: safety steps, NFS exports, SMB shares, quotas, snapshot restore and revert, and SyncIQ failover and failback, from Dell's OneFS 9.13 guides."
---
# PowerScale — Procedures

<div class="kb-summary">
PowerScale (OneFS 9.13) procedures from Dell's OneFS CLI Administration Guide and Command Reference: safety steps, checks before and after a change, creating NFS exports, SMB shares and quotas, restoring from snapshots, and SyncIQ failover and failback.

*Applies to: PowerScale (Isilon) 9.x*
</div>

## Before you begin

<!-- b1-ps -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Safety steps"
n_b: "Checks before"
n_c: "One change"
n_d: "Checks after"
n_e: "Owner confirms"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```
Commands and steps come from Dell's **PowerScale OneFS 9.13 CLI Administration Guide** and **CLI Command Reference**.
Nothing was run on a real cluster. Check the guide for your OneFS version before you use them.

## Before Any PowerScale Change

1. Confirm the **cluster, access zone, path, export or share, and owner**. A name alone isn't enough.
2. Find everything that uses the path: NFS exports, SMB shares, quotas, snapshot schedules, SyncIQ policies and apps.
3. Make sure there's a **tested backup or replica** that the change can't damage.
4. Save the current settings (the `view` and `list` output), plan how to undo the change, and get approval.
5. Make one change at a time. **If anything unexpected happens, stop** and contact Dell Support.

| Action | Risk |
|---|---|
| **Revert a snapshot** | The directory goes back to the snapshot. **Changes made after it are lost** |
| **SyncIQ allow-write or resync-prep** | Changes which cluster can be written to. Done in the wrong order, **data on one side can be lost** |
| **Change an export, share or zone** | Clients can lose access, or get access they shouldn't have |
| **Lower or enforce a quota** | Writes can start failing for users and apps |

## Checks Before and After a Change

```text
isi status
isi event groups list
isi job jobs list
isi sync jobs list
isi quota quotas list --exceeded
```

Compare the results before and after, and ask the application owners to confirm the service.

## Create an NFS Export

```text
isi nfs exports create <path> --zone <zone> --clients <client>
isi nfs exports list --zone <zone>
```

Limit `--clients` to the hosts that need access. Check from a client that it can mount the export.

## Create an SMB Share

```text
isi smb shares create <name> <path> --zone <zone>
isi smb shares view <name> --zone <zone>
```

Set share permissions and file permissions to what the owner approved, then test from a client.

## Create a Directory Quota

```text
isi quota quotas create <path> directory --advisory-threshold <size> --hard-threshold <size>
isi quota quotas view --path <path> --type directory
```

A hard threshold stops writes when it's reached. Agree the limits with the owner first.

## Restore a File From a Snapshot

Dell's guide restores files by copying them from the snapshot directory under `/ifs/.snapshot`:

```text
isi snapshot snapshots list
ls /ifs/.snapshot/<snapshot-name>/<directory>
cp -a /ifs/.snapshot/<snapshot-name>/<directory>/<file> /ifs/<directory>/<file>_restored
```

Copy to a new name first, check it with the owner, then replace the original if they agree.

## Revert a Directory to a Snapshot

**This overwrites the directory.** Everything written after the snapshot is lost. Take a new snapshot of the current
state first if it might be needed. The guide's steps:

```text
isi snapshot snapshots view <snapshot>
isi job jobs start domainmark --root <path> --dm-type SnapRevert
isi_for_array isi_flush
isi job jobs start snaprevert --snapid <id>
```

Wait for the DomainMark job to finish before `isi_flush`, and for `isi_flush` to finish before the SnapRevert job. Dell
notes SnapRevert may fail if clients have files open on the path.

## SyncIQ Failover

Do this for each replication policy, following Dell's guide for your version:

1. If the primary cluster is online, stop all writes to the policy's path, and set the policy to run only manually:
   `isi sync policies modify <policy> --schedule ""`.
2. On the secondary cluster: `isi sync recovery allow-write <policy>`.
3. Direct users to the secondary cluster.

To undo a failover before anything changes on the secondary cluster: `isi sync recovery allow-write <policy> --revert`.
This doesn't copy changed data back to the primary cluster.

## SyncIQ Failback

Read Dell's caution first: `resync-prep` makes the primary path read-only and **reverts changes made on the primary
since the failover**. Take a snapshot of the source path first if that data must be kept.

1. On the primary cluster: `isi sync recovery resync-prep <policy>`. This creates `<policy>_mirror` on the secondary.
2. Stop clients using the secondary cluster.
3. On the secondary cluster: `isi sync jobs start <policy>_mirror`.
4. On the primary cluster: `isi sync recovery allow-write <policy>_mirror`.
5. On the secondary cluster: `isi sync recovery resync-prep <policy>_mirror`.
6. Direct clients back to the primary cluster.

## Verify

- The checks after the change match the checks before it, with no new events
- Clients can reach the export, share or data they should, and no more
- For SyncIQ, `isi sync policies list` and `isi sync reports list` show the expected policy state

---

## See also

- [Powerscale — Health Checks](../health-checks/)
- [Powerscale — CLI Reference](../cli-reference/)
- [Powerscale — Common Issues](../../troubleshooting/common-issues/)
