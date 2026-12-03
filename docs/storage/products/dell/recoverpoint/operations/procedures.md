---
tags:
  - dell
  - operations
description: "RecoverPoint procedures: adding consistency groups, bookmarking for CDP recovery, image access (enable test copy), failover, and image disable procedure."
---
# RecoverPoint — Procedures

<div class="kb-summary">
RecoverPoint procedures: adding consistency groups, bookmarking for CDP recovery, image access (enable test copy), failover, and image disable procedure.

*Applies to: RecoverPoint 5.x*
</div>

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Change Readiness

- [ ] All CGs are in a Consistent state before beginning any storage-side or server-side maintenance
- [ ] Current RPO for each production CG has been noted as a pre-change baseline
- [ ] Journal capacity has sufficient headroom to absorb the expected I/O during the maintenance window (rule of thumb: journal should be < 50% at start of window)
- [ ] RecoverPoint CLI access (SSH to RPA) is confirmed and credentials are available
- [ ] DR site RecoverPoint cluster is reachable and healthy
- [ ] Maintenance window duration has been agreed and does not exceed the journal protection window

| Item | Status | Notes |
|---|---|---|
| All CGs in Consistent state | | |
| Pre-change RPO baseline recorded | | |
| Journal headroom sufficient (< 50% at window start) | | |
| RPA CLI access confirmed | | |
| DR site cluster healthy and reachable | | |
| Window duration within journal protection window | | |

---

## Incident Triage

**On alert or issue:**
1. Log in to the RecoverPoint CLI (`ssh <rpa-cluster-mgmt-ip> -l admin`) and run `get_groups`, then
   `get_group_state group=<cg_name>` for each group that isn't replicating
2. Run `get_events_log` to check for errors and warnings
3. Run `get_rpa_states` to check every RPA, and `get_cluster_traffic_statistics` for traffic between clusters
4. If a group is paused or a journal is filling, check its copies and links with `get_group_statistics group=<cg_name>`
5. If image access was left on after a DR test, finish the test in **Recovery > Manage Recovery** (or run
   `disable_image_access group=<cg_name> copy=<copy_name>`). This can discard changes made to the test copy, so
   check with the test owner first
6. If an RPA is down, check its hardware or VM, its network and its storage, then open a Dell support case

| Symptom | Likely Cause | Action |
|---|---|---|
| Group paused or in error (not paused by you) | Journal full, network failure or storage issue | Check the group with `get_group_state group=<cg_name>` and the events with `get_events_log` |
| Lag above the RPO | Link congestion or not enough bandwidth | Check `get_cluster_traffic_statistics` and the WAN QoS for replication traffic |
| Image access left on after a DR test | DR test not finished | Finish the test in **Recovery > Manage Recovery**, after checking with the test owner |
| RPA down | Hardware, VM or network failure | Check `get_rpa_states`, then the RPA's hardware or VM, and open a Dell support case |

---

## Maintenance Window

**Pausing replication for a storage or server maintenance window:**

!!! warning "Pause transfer. Don't disable the group"
    Dell's Administrator's Guide says that disabling a consistency group stops all replication, **deletes its
    journals**, and causes a **full sweep** when the group is enabled again. To stop replication for a short window,
    use **Pause Transfer**, not **Disable Group**.

1. Confirm every group is replicating normally before you pause it
2. Pause transfer: in Unisphere for RecoverPoint, select **Protection > Manage Protection**, select the group, and
   click **Pause Transfer** on the **Status** tab. For all groups in a group set, use **Protection > Group Sets**
   and click **Pause Transfer**. In the RP4VMs CLI: `pause_transfer group=<cg_name> copy=<copy_name>`
3. Do the maintenance on the protected storage or servers
4. Start transfer again the same way (**Start Transfer**, or `start_transfer group=<cg_name> copy=<copy_name>`).
   A short initialization follows
5. Watch the group with `get_group_state group=<cg_name>` until it is replicating normally
6. Confirm the lag is back within your RPO

**DR test image access procedure:**

1. Select **Recovery > Test a Copy** and follow the wizard: choose the copy and the point in time (a bookmark or a
   time in the protection window)
2. Run the DR test workload
3. When the test is done, select **Recovery > Manage Recovery** and choose **Finish Testing** for the copy. This
   can discard changes made to the test copy: protect anything you need first
4. Confirm the group is replicating normally again

---

## Post-Change Validation

- [ ] Every group is replicating normally (`get_groups`, then `get_group_state group=<cg_name>`)
- [ ] The lag of every production group is back within its RPO
- [ ] Journal use is back to the pre-change baseline (check it in Unisphere for RecoverPoint)
- [ ] No image access sessions are active
- [ ] `get_events_log` shows no new errors
- [ ] The DR site's cluster is healthy and reachable

---

## Failover

RecoverPoint supports two failover modes:

| Mode | Description | Impact on Replication | When to use |
|---|---|---|---|
| Image Access (DR Test) | Non-disruptive — accesses a DR copy snapshot; production replication continues | Transfer continues; distribution to the copy pauses until the test ends | Quarterly DR tests; point-in-time validation |
| Failover (Production DR) | Disruptive — production copy is demoted; DR copy becomes production | Requires failback procedure to restore normal replication direction | Declared DR events; production site failure |

For planned DR tests, use Image Access. Invoke a full failover only on declared DR events.

### Bookmark-Based Recovery Flow

![Bookmark-Based Recovery Flow](../../../../../assets/recoverpoint-proc-bookmark-based-recovery-flow.svg)

```d2
direction: right

listBookmarks: "List Available Bookmarks\nget_images group=cgname" {shape: rectangle}
selectBookmark: "Select Target Bookmark\n(or timestamp" {shape: rectangle}
enableImageAccess: "Enable Image Access\nRecovery > Test a Copy" {shape: rectangle}
confirmImageAccess: "Confirm Image Access Active\nget_group_state group=cgname" {shape: rectangle}
mountVolumes: "Mount DR Volumes\n(host-level step — SAN zoning / masking" {shape: rectangle}
validateApp: "Validate Application Data\n(app team confirms" {shape: rectangle}
disableImageAccess: "Disable Image Access\nManage Recovery > Finish Testing" {shape: rectangle}
confirmActive: "Confirm CG Returns to ACTIVE\nget_groups" {shape: rectangle}

listBookmarks -> selectBookmark
selectBookmark -> enableImageAccess
enableImageAccess -> confirmImageAccess
confirmImageAccess -> mountVolumes
mountVolumes -> validateApp
validateApp -> disableImageAccess
disableImageAccess -> confirmActive
```

### Post-Failover Validation

![Post-Failover Validation](../../../../../assets/recoverpoint-proc-post-failover-validation.svg)

```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
# Confirm DR copy is now in production role
get_groups

# Confirm no stale image access sessions
get_group_state group=<cg_name>


# Check for any active alarms
get_events_log
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to connect to RPA cluster at 192.168.42.10` | Verify network connectivity and that the RecoverPoint management interface is accessible on port 7225. |
    | `Error: Group 7a3f8c2e-91b4-4d2a-b6f1-2c5e9d1a4b7f is in Paused state` | Resume replication using `groups resume <group-id>` before confirming production role transition. |
    | `Error: Stale image access session detected on copy copy-dr-02` | Disconnect the session with `image access disconnect <session-id>` before proceeding with failover. |
| Check | Expected Result |
|---|---|
| DR copy role | Now marked as Production |
| CG state | ACTIVE (replicating back to original site, or paused) |
| Image access | None active |
| Journal | < 70% utilization |
| Alarms | No critical alarms |

### Failover and Failback Sequence

![Failover and Failback Sequence](../../../../../assets/recoverpoint-proc-failover-and-failback-sequence.svg)

```mermaid
sequenceDiagram
    participant ops as Operations Team
    participant rp as Unisphere for RecoverPoint
    participant drHosts as DR Hosts

    Note over ops,drHosts: Declared DR event (approved)
    ops->>rp: Recovery > Fail Over (Test a Copy and Fail Over wizard)
    rp-->>ops: DR copy tested, then becomes production
    ops->>drHosts: Start applications at the DR site

    Note over ops,drHosts: Primary site restored: fail back
    ops->>rp: Fail over again, to the original production copy
    rp-->>ops: Original production copy restored
    ops->>drHosts: Stop DR applications
```

### Failback — Return to Original Production Site

![Failback — Return to Original Production Site](../../../../../assets/recoverpoint-proc-failback-return-to-original-production-site.svg)

After DR operations are complete and the primary site is restored:

!!! danger "Get approval and follow Dell's wizard"
    Failing back changes which copy is production. Get change approval, stop the applications at the DR site
    first, and make sure only one site writes to the data.

Failing back is a second failover, back to the original production copy. Select **Recovery > Fail Over** and follow
Dell's **Test a Copy and Fail Over** steps for your version. The CLI steps that were here (reverse replication,
then a failback command) aren't in Dell's guides.

## Recovery

RecoverPoint supports three recovery scenarios, each using the journal to restore data to a consistent point in time:

| Scenario | Description | Disruption |
|---|---|---|
| DR Test (Image Access) | Mount DR copy at a point in time; validate without impacting replication | Minimal: transfer continues; distribution to the copy pauses |
| Full Failover | Production site unavailable; DR copy becomes new production | Disruptive — requires failback to restore direction |
| Point-in-Time Recovery | Recover to a specific bookmark or timestamp (e.g., before ransomware or corruption) | Targeted — only affects the specific CG |

### DR Test — Image Access Recovery

![DR Test — Image Access Recovery](../../../../../assets/recoverpoint-proc-dr-test-image-access-recovery.svg)

1. Select **Recovery > Test a Copy** and follow the wizard. Choose the copy and the point in time: a bookmark, or a
   time in the protection window.
2. Mount the volumes at the DR site and check the application (a host step).
3. **STOP before you finish:** finishing can discard changes made to the test copy. Protect anything you need, and
   get approval before you continue.
4. Select **Recovery > Manage Recovery** and choose **Finish Testing** for the copy.
5. Confirm the group is replicating normally again.

To check from the RP4VMs CLI:

```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
get_images group=<cg_name> copy=<copy_name>      # points in time you can test
get_group_state group=<cg_name>                  # image access and replication state
```

```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

### Full Failover — Production Site Down

![Full Failover — Production Site Down](../../../../../assets/recoverpoint-proc-full-failover-production-site-down.svg)

!!! danger "Failover steps removed: both copies could run at once"
    They only had a comment to check that production was unreachable. That **doesn't prove it's off**. Never force a recovery because production still responds. Make sure production is stopped, or fully cut off from users and storage. Protect both copies, and get written approval for any data that will be lost. Then use Dell's guide for your exact version, or contact Dell support. If you aren't sure, **don't switch copies**. This is a general safety rule, not a vendor procedure.

### Point-in-Time Recovery

![Point-in-Time Recovery](../../../../../assets/recoverpoint-proc-point-in-time-recovery.svg)

!!! danger "Point-in-time recovery steps removed: changes could be lost"
    They made the copy writable, then turned off access without protecting its changes. A copy from before an attack **isn't proof that it's clean**. Protect both copies and the evidence. Test on an isolated system, and have security and the data owner check the copy. Don't turn off image access until any changes are protected. Use Dell's guide for your exact version, or contact Dell support. This is a general safety rule, not a vendor procedure.

### Post-Recovery Validation

![Post-Recovery Validation](../../../../../assets/recoverpoint-proc-post-recovery-validation.svg)

```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
# Confirm no image access sessions remain active
get_group_state group=<cg_name>

# Confirm CG is ACTIVE and replicating
get_groups

# Confirm RPO is back within SLA
get_group_state group=<cg_name>


# Confirm no active alarms
get_events_log
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `groups: command not found` | Verify you are logged into the RecoverPoint CLI console or source the appropriate environment setup script. |
    | `Group <cg_name> not found or invalid` | Replace `<cg_name>` with the actual consistency group name (e.g., `production-db-cg`) and verify the group exists with `groups list`. |
    | `RPO threshold exceeded: current 450s > SLA 300s` | Check replication link bandwidth and target array performance; if persistent, increase journal size or adjust SLA target. |
### Recovery RTO/RPO Reference

![Recovery RTO/RPO Reference](../../../../../assets/recoverpoint-proc-recovery-rto-rpo-reference.svg)

| Recovery Type | Typical RTO | RPO |
|---|---|---|
| DR Test (image access) | 15–30 minutes | RPO at time of bookmark |
| Full failover | 30–90 minutes (plus app validation) | RPO at last journal point |
| Point-in-time recovery | 30–60 minutes | Any point within journal window |

---

## Add Volumes to a Consistency Group

In RecoverPoint (classic), a volume joins a group as a replication set. Dell's Administrator's Guide does this in
Unisphere for RecoverPoint:

1. Select **Protection > Manage Protection**.
2. In the left pane, select the consistency group.
3. Select the **Replication Sets** tab and click **Add Replication Sets**, then follow the wizard.

The `add_volumes_to_group` command that was here isn't in Dell's guides.

After adding volumes, verify the CG protection status to confirm the new volumes are being replicated:

```bash
get_group_state group=<cg-name>
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Group '<cg-name>' not found` | Verify the group name with `group list` and use the exact name from the output. |
    | `Error: Connection timeout to RecoverPoint appliance` | Check network connectivity to the RecoverPoint management interface and verify credentials are still valid. |
Confirm the CG returns to ACTIVE state with all volumes included before closing the change. If the CG shows a degraded state after adding volumes, check storage connectivity and journal capacity.

---

## Perform an Image Access (Test Failover)

Image access mounts a point in time of a copy at the recovery site for testing. Transfer from production
continues while you test.

1. Select **Recovery > Test a Copy**
2. Choose the copy and the point in time: a bookmark, or a time in the protection window
3. Follow the wizard to give the recovery hosts access to the image
4. Mount the volumes at the recovery site and test the application
5. When testing is done, select **Recovery > Manage Recovery** and choose **Finish Testing**. This can discard
   changes made to the test copy
6. Confirm the group is replicating normally and the lag is back within the RPO

---

## Change RPO Target

The RPO is set per link in the group's link policy (Dell's default is 25 seconds):

1. Select **Protection > Manage Protection**
2. Select the consistency group and click the **Link Policy** tab
3. Change the **RPO** for the link (in MB, GB, writes, seconds, minutes or hours)
4. Apply the change, then watch the group's lag to confirm it meets the new RPO

RecoverPoint doesn't guarantee the RPO unless application regulation is on: by default it tries to meet the RPO
without slowing the production hosts.

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Recoverpoint — Health Checks](../health-checks/)
- [Recoverpoint — CLI Reference](../cli-reference/)
- [Recoverpoint — Common Issues](../../troubleshooting/common-issues/)
