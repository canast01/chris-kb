---
tags:
  - netapp
  - operations
description: "SnapMirror procedures: create, update, pause, fail over, fail back, test and delete relationships."
---
# SnapMirror — Procedures

<div class="kb-summary">
SnapMirror procedures: create, update, pause, fail over, fail back, test and delete relationships.

*Applies to: SnapMirror*
</div>

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

In these examples, `svm1:vol1` is the original source and `svm2:vol1_dr` is the original
destination. They're for **async volume mirrors**. Don't use them for vaults or active
sync. Synchronous and storage VM (SVM) relationships have their own notes below.

!!! danger "Resync can delete data"
    `snapmirror resync` **removes data on its destination** that's newer than the latest
    common snapshot. Before you run it, confirm which copy has the data you need. Don't
    use `-force`: it skips the confirmation. If there's no common snapshot, resync fails.
    Initializing again copies everything, so ask NetApp Support first.

---

## Change Readiness

- [ ] Every relationship is healthy and its lag is within your recovery point objective (RPO)
- [ ] No relationship is unexpectedly `Broken-off`
- [ ] The destination has enough free space
- [ ] You know each relationship's policy type, because the steps differ

```bash
# On the destination cluster
snapmirror show -fields state,status,healthy,unhealthy-reason,lag-time,policy-type
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html
```

## Create a SnapMirror Relationship

Follow [Deploy](../../deploy/) to peer the clusters and SVMs, create a destination volume,
and create and initialize the relationship.

## Update SnapMirror Manually

```bash
# On the destination cluster
snapmirror update -destination-path svm2:vol1_dr
snapmirror show -destination-path svm2:vol1_dr -fields state,status,healthy,lag-time,last-transfer-error
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-update.html
```

Wait until the transfer finishes, and check it with `snapmirror show-history`. The `show`
output can be out of date. Lag is the age of the **exported snapshot**, so a vault's lag
can stay high after an update that had no new matching snapshots to copy.

## Quiesce and Resume

`quiesce` stops future transfers, but lets a current async transfer finish. Wait for
`Quiesced`. The relationship stays quiesced after a restart, so remember to resume it.

```bash
# On the destination cluster
snapmirror quiesce -destination-path svm2:vol1_dr
snapmirror show -destination-path svm2:vol1_dr -fields status

# After maintenance
snapmirror resume -destination-path svm2:vol1_dr
snapmirror update -destination-path svm2:vol1_dr
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-quiesce.html
```

- **Synchronous:** quiescing stops synchronous replication, so you lose zero-RPO
  protection. The last `update` command above is for async relationships only.
- **Active sync:** quiesce **isn't supported** with `automated-failover` or
  `automated-failover-duplex` policies. Use NetApp's active sync docs.

## Schedule Management

```bash
# On the destination cluster. Every hour, on the hour:
job schedule cron create -name hourly-sm -hour all -minute 0
snapmirror modify -destination-path svm2:vol1_dr -schedule hourly-sm
snapmirror show -destination-path svm2:vol1_dr -fields schedule
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/data-protection/create-replication-job-schedule-task.html
```

`-hour 0 -minute 0` runs **once a day, at midnight**. If you copied our old example, which
called that "hourly", check your schedules. For volume relationships, the shortest
supported interval is **5 minutes** for FlexVol and **30 minutes** for FlexGroup.

---

## Failover Procedure

### Planned failover (the source still works)

```d2
direction: down

stop_apps_and_source_writes: "Stop apps and source writes" {shape: rectangle}
update_the_relationship: "Update the relationship" {shape: rectangle}
confirm_the_update_succeeded: "Confirm the update succeeded" {shape: rectangle}
quiesce_and_wait_for_quiesced: "Quiesce and wait for Quiesced" {shape: rectangle}
break_the_mirror: "Break the mirror" {shape: rectangle}
open_client_access_on_the_dr_copy: "Open client access on the DR copy" {shape: rectangle}

stop_apps_and_source_writes -> update_the_relationship
update_the_relationship -> confirm_the_update_succeeded
confirm_the_update_succeeded -> quiesce_and_wait_for_quiesced
quiesce_and_wait_for_quiesced -> break_the_mirror
break_the_mirror -> open_client_access_on_the_dr_copy
```

1. Stop the applications and block client writes to the source. Keep them stopped.
2. Update the relationship, then **wait until it finishes**. Check that it succeeded and
   that your final changes were copied. If it failed, stop here.
3. Follow the steps below. If any transfer is still running, don't abort it: wait.
4. Give clients access to the destination, then start the applications there.

### Unplanned failover (the source is down)

```d2
direction: down

block_writes_to_the_old_source: "Block writes to the old source" {shape: rectangle}
save_state_snapshots_and_lag: "Save state, snapshots and lag" {shape: rectangle}
quiesce_the_relationship: "Quiesce the relationship" {shape: rectangle}
abort_only_if_a_transfer_is_stuck: "Abort only if a transfer is stuck" {shape: rectangle}
wait_for_quiesced_then_break: "Wait for Quiesced, then break" {shape: rectangle}
open_client_access_on_the_dr_copy: "Open client access on the DR copy" {shape: rectangle}

block_writes_to_the_old_source -> save_state_snapshots_and_lag
save_state_snapshots_and_lag -> quiesce_the_relationship
quiesce_the_relationship -> abort_only_if_a_transfer_is_stuck
abort_only_if_a_transfer_is_stuck -> wait_for_quiesced_then_break
wait_for_quiesced_then_break -> open_client_access_on_the_dr_copy
```

1. Make sure nothing can write to the old source, even if it comes back.
2. Save the state, snapshot names and lag **before** you break the relationship. Changes
   made after the exported snapshot aren't on the destination.
3. Don't update from a failed source: its changes may be damaged.
4. Follow the steps below.

```bash
# On the destination cluster
snapmirror quiesce -source-path svm1:vol1 -destination-path svm2:vol1_dr

# Only if a transfer is stuck in an unplanned failover. Not needed for synchronous.
snapmirror abort -source-path svm1:vol1 -destination-path svm2:vol1_dr

# Continue only when the status is Quiesced
snapmirror show -destination-path svm2:vol1_dr -fields state,status

snapmirror break -source-path svm1:vol1 -destination-path svm2:vol1_dr
snapmirror show -destination-path svm2:vol1_dr -fields state,status
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/data-protection/make-destination-volume-writeable-task.html
```

The mirror state should now be `Broken-off`. Then
[set up client access](https://docs.netapp.com/us-en/ontap/data-protection/configure-destination-volume-data-access-concept.html):

- **NAS:** mount the volume at the same junction path, apply the share permissions, export
  policies and quotas, then redirect and remount the clients.
- **SAN:** map the LUNs, create any iSCSI sessions you need, then rescan the hosts.

---

## Resync Procedure

### Protect the original source again after a failover

```d2
direction: down

confirm_dr_has_the_correct_data: "Confirm DR has the correct data" {shape: rectangle}
save_any_changes_from_the_old_source: "Save any changes from the old source" {shape: rectangle}
resync_from_dr_to_the_old_source: "Resync from DR to the old source" {shape: rectangle}
check_the_state_health_and_lag: "Check the state, health and lag" {shape: rectangle}

confirm_dr_has_the_correct_data -> save_any_changes_from_the_old_source
save_any_changes_from_the_old_source -> resync_from_dr_to_the_old_source
resync_from_dr_to_the_old_source -> check_the_state_health_and_lag
```

Use this when `svm2:vol1_dr` is serving clients and `svm1:vol1` has been repaired.
**This replaces newer data on `svm1:vol1`.** Save any changes you need from it first.

```bash
# On the ORIGINAL SOURCE cluster: copy from svm2 back to svm1
snapmirror resync -source-path svm2:vol1_dr -destination-path svm1:vol1
snapmirror show -destination-path svm1:vol1 -fields state,status,healthy,lag-time
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/data-protection/reactivate-original-source-volume-task.html
```

### Failback

```d2
direction: down

stop_all_client_access_to_dr: "Stop all client access to DR" {shape: rectangle}
run_the_final_update: "Run the final update" {shape: rectangle}
confirm_the_update_succeeded: "Confirm the update succeeded" {shape: rectangle}
quiesce_and_wait_for_quiesced: "Quiesce and wait for Quiesced" {shape: rectangle}
break_and_delete_the_reversed_copy: "Break and delete the reversed copy" {shape: rectangle}
release_the_reversed_copy: "Release the reversed copy" {shape: rectangle}
check_the_data_on_the_source: "Check the data on the source" {shape: rectangle}
resync_to_dr_then_open_source_access: "Resync to DR, then open source access" {shape: rectangle}

stop_all_client_access_to_dr -> run_the_final_update
run_the_final_update -> confirm_the_update_succeeded
confirm_the_update_succeeded -> quiesce_and_wait_for_quiesced
quiesce_and_wait_for_quiesced -> break_and_delete_the_reversed_copy
break_and_delete_the_reversed_copy -> release_the_reversed_copy
release_the_reversed_copy -> check_the_data_on_the_source
check_the_data_on_the_source -> resync_to_dr_then_open_source_access
```

Start only when the reversed relationship is healthy and its first resync has finished.

1. **Stop the applications and all client access to `svm2:vol1_dr`.** Keep them stopped
   until step 5. `vserver stop` stops the **whole SVM**, so check what else uses it.
2. On the **original source** cluster, run a final update and **wait until it succeeds**.
   If it fails, stop here: breaking now would lose the latest changes.
3. Quiesce and wait for `Quiesced`, then break and delete the reversed relationship.
4. On the **original destination** cluster, release the reversed relationship.
5. Check the data on `svm1:vol1`, and confirm that nothing is using the DR copy. Resync in
   the original direction, then give clients access to `svm1:vol1`.

```bash
# ORIGINAL SOURCE cluster. Clients are stopped.
snapmirror update -source-path svm2:vol1_dr -destination-path svm1:vol1
snapmirror show -destination-path svm1:vol1 -fields status,healthy,last-transfer-error

# Only after the final update has succeeded
snapmirror quiesce -source-path svm2:vol1_dr -destination-path svm1:vol1
snapmirror show -destination-path svm1:vol1 -fields status

# Only when the status is Quiesced
snapmirror break -source-path svm2:vol1_dr -destination-path svm1:vol1
snapmirror delete -source-path svm2:vol1_dr -destination-path svm1:vol1
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/data-protection/reactivate-original-source-volume-task.html
```

```bash
# ORIGINAL DESTINATION cluster
snapmirror release -source-path svm2:vol1_dr -destination-path svm1:vol1

# Replaces newer data on svm2:vol1_dr. Check step 5 first.
snapmirror resync -source-path svm1:vol1 -destination-path svm2:vol1_dr
snapmirror show -destination-path svm2:vol1_dr -fields state,status,healthy,lag-time
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/data-protection/reactivate-original-source-volume-task.html
```

If you stopped `svm2`, start it again if other volumes need it. Make sure clients can't
use the old paths.

## SVM disaster recovery

SVM relationships use paths that end in a colon, such as `svm1:`. The order of the steps
**isn't the same** as for a volume. All steps with commands:
[Storage VM Recovery](../svm-dr/). In short:

- **[Failover](https://docs.netapp.com/us-en/ontap/data-protection/make-svm-destination-volumes-writeable-task.html):**
  quiesce, abort and break the relationship. If you used `-identity-preserve true`, stop
  the source SVM **before** you start the destination SVM. Otherwise both could be active.
- **[Failback](https://docs.netapp.com/us-en/ontap/data-protection/reactivate-original-source-svm-task.html):**
  pause the applications to avoid losing data. Create the reversed relationship with the
  same settings, then resync it. Stop the DR SVM, **confirm that it's stopped**, then run
  the final update. Continue with the rest of NetApp's steps.

## Test failover

From ONTAP 9.14.1, use **Protection > Relationships > Test Failover** in System Manager on
the destination cluster. It tests a **clone**, so replication keeps running. SnapLock
vaults aren't supported. Use **Clean Up Test Failover** when you finish. Keep test clients
away from production:
[NetApp's steps](https://docs.netapp.com/us-en/ontap/data-protection/create-delete-snapmirror-failover-test-task.html).

## Delete a Relationship

You don't need to break a relationship before you delete it, unless you want to keep a
writable copy. This ends protection, so **don't delete its snapshots yourself**.
`release` deletes the source snapshots that SnapMirror made for this relationship. To keep
them, add `-relationship-info-only true`.

```bash
# Destination cluster
snapmirror quiesce -destination-path svm2:vol1_dr
snapmirror delete -source-path svm1:vol1 -destination-path svm2:vol1_dr

# Source cluster: keeps the snapshots, in case you need to resync later
snapmirror release -source-path svm1:vol1 -destination-path svm2:vol1_dr -relationship-info-only true
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/data-protection/delete-volume-replication-relationship-task.html
```

Delete the destination volume only after you've confirmed that nobody needs its data.

## Set up active sync (formerly SM-BC)

Active sync protects **consistency groups**, not single volumes. It needs a Mediator, and
the steps depend on your design. Start with [Active Sync](../active-sync/), then use
NetApp's guides to
[set up protection](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/protect-task.html) and
[check the requirements](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/prerequisites-reference.html).
NAS support starts in ONTAP 9.19.1.

---

## Verify

- [ ] Every expected relationship exists, and its state matches its policy type
- [ ] `snapmirror show -healthy false` lists nothing, **and** the full list is complete
- [ ] Lag is within your RPO, and nothing is still quiesced by mistake
- [ ] Application owners have checked the data

---

## See also

- [Snapmirror — Health Checks](../health-checks/)
- [Snapmirror — CLI Reference](../cli-reference/)
- [Snapmirror — Common Issues](../../troubleshooting/common-issues/)
