---
tags:
  - dell
  - operations
description: "SRDF/A procedures: establishing SRDF/A groups, cycle time tuning, DSE (Delta Set Extension) management, failover and failback, and link fault recovery."
---
# SRDF/A — Procedures

<div class="kb-summary">
SRDF/A procedures: establishing SRDF/A groups, cycle time tuning, DSE (Delta Set Extension) management, failover and failback, and link fault recovery.

*Applies to: SRDF/A*
</div>

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](#before-any-srdf-change) and Dell's guide for
    your version.

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** safe to run during business hours unless a step is marked ⚠ (causes interruption)
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Before Any SRDF Change

!!! danger "The wrong action can overwrite your newest data"
    **After a failover, R2 may have the newest data.** A device called R1 may not have the
    right data, and the names can change after a swap. Never run several actions together,
    and don't use `-force` or `-symforce` to clear an error. **Don't use `-noprompt`.** It
    skips a final check.

This shows what some actions do in Dell's **Solutions Enabler 10.4 SRDF CLI guide (April
2026)**. Other versions, SRDF/Metro, Star, Smart DR, cascaded and concurrent setups can work
differently.

| Action | What it does |
|---|---|
| **Full establish** | Marks **all of R2** as out of date, then copies **R1 over R2** |
| **Full restore** | Copies **R2 over R1** |
| **Failback** | Stops host writes to R2, copies R2's changes to R1, then allows writes to R1 |
| **Update** | Copies R2's changes to R1 while hosts can still write to R2 |
| **Failover** | Allows writes to R2. It only blocks R1 **if R1 is working**, so it might not block it in a disaster |
| **Split** | Stops copying and allows writes to R2. **Both sides can then change** |

With the force option, **failback and update can also overwrite changes made on R1**. Other
actions have their own risks, so check each one in the guide.

1. For a real outage, tell the incident lead and contact Dell Support **now**. **Losing
   contact with a site doesn't prove its hosts have stopped writing.**
2. Save the results from **both arrays**, if you can reach them. Record the array IDs, RDF
   groups, devices, roles, states, invalid tracks and times. **If you can't check one side,
   its state is unknown.**
3. Check which hosts can write to each copy. Ask the app owners **which copy has the right
   data**, and how much data loss they accept.
4. **Block writes to the other copy in a way you can check.** Don't rely only on an SRDF
   action to block a site you can't reach.
5. Protect the right copy, and any snapshots or separate backups. Stop automatic jobs that
   could delete, expire or overwrite them. Check this with Dell Support first.
6. Use the guide for your **exact version and SRDF setup**. Write down the source, target
   and copy direction for **every device pair**. Have a second person check them.
7. Get approval for **one action**. Check its result on both arrays before you choose the
   next. **If anything is unexpected, stop.** Don't retry, force or reverse it.
8. Have the app owners check their data before users return. Don't start replication again
   until the **copy direction** has been checked again.

If SRDF commands from an old page have been run, **don't run anything else to undo them**.
Save the results, protect every copy, and contact Dell Support.

---

## Change Readiness

- [ ] All SRDF/A pairs are in Consistent state before beginning any storage changes on R1 or R2 devices
- [ ] SRDF/A link bandwidth headroom has been confirmed — check current utilization is not at saturation
- [ ] SYMCLI host access to both R1 and R2 arrays is confirmed and credentials are available
- [ ] RDF group configuration is documented (RDF group number, R1 SID, R2 SID, cycle time)
- [ ] DR site personnel are available and contactable during the maintenance window
- [ ] If the change involves R2 devices, confirm that activating R2 (failover) is not required during the window

| Item | Status | Notes |
|---|---|---|
| All SRDF/A pairs in Consistent state | | |
| SRDF link bandwidth headroom confirmed | | |
| SYMCLI access to R1 and R2 confirmed | | |
| RDF group number and SIDs documented | | |
| DR site personnel available | | |
| R2 activation not required during window | | |

---

## Maintenance Window

**Safe suspend procedure for SRDF/A (e.g., before a storage upgrade affecting R1 or R2):**

1. Confirm all pairs are in Consistent state
2. Suspend SRDF/A replication for the RDF group:

   !!! danger "SRDF command removed"
       It could overwrite the newest data, let both sites write, or stop replication. **Use the
       [SRDF safety steps](#before-any-srdf-change) and Dell's guide for your version** instead.

3. Confirm pairs are now in the Suspended state:
   ```bash
   symrdf list -sid <r1_sid> -rdfg <rdf_group_number>
   ```
4. Perform the planned maintenance on R1 or R2 devices
5. Resume SRDF/A replication after maintenance:

   !!! danger "SRDF command removed"
       It could overwrite the newest data, let both sites write, or stop replication. **Use the
       [SRDF safety steps](#before-any-srdf-change) and Dell's guide for your version** instead.

6. Monitor resync — delta marks should decrease; pairs should return to Consistent state

---

## Failover Procedure

### Overview

![Overview](../../../../../assets/srdf-a-proc-overview.svg)

SRDF/A failover promotes R2 volumes to read/write. Because SRDF/A is asynchronous, R2 is consistent to the last **completed cycle** rather than the last write, so there is an inherent RPO equal to the lag at the moment of failure. Before failing over, always check the cycle state and lag to understand the data exposure window.

Planned failover (site still accessible) uses `-establish` to immediately reverse replication after the split. Unplanned failover (primary site down) uses the standard `failover` command and requires a separate restore+establish sequence to recover replication.

### Failover Decision Flow

![Failover Decision Flow](../../../../../assets/srdf-a-proc-failover-decision-flow.svg)

```d2
direction: down

s1: "Stop and check both arrays" {shape: rectangle}
s2: "Find the copy with the right data" {shape: rectangle}
s3: "Block writes to the other copy" {shape: rectangle}
s4: "Check the copy direction" {shape: rectangle}
s5: "Get approval and expert help" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

| RPO Factor | How to Check | Acceptable Threshold |
|---|---|---|
| Cycle lag at failover | `query -detail` Lag field | Depends on SLA; typical < 30 s |
| Cycles lost (in-flight) | Transmitting state at failover | 0-1 cycles |
| DSE overflow data | DSE utilization at failover | Ideally 0% |
| Time since last Consistent | Last Consistent timestamp | Per business RPO agreement |

### Post-Failover Steps

![Post-Failover Steps](../../../../../assets/srdf-a-proc-post-failover-steps.svg)

!!! danger "Don't write to a disk to test it"
    `dd` can overwrite live data, including the partition table and file system. Don't use
    the old write test. After a failover, **R2 may be your only good copy**.

Match the disk's **WWN and size** with the array. Check that **every expected path** works,
then check the host and array logs. Only test performance on an approved test volume **with
no data you need**. If the old test was run, **stop using that disk**, don't repair or
format it, and contact its owner and Support.

Check that hosts **can't write to R1**. Use Dell's guide to check R2's state, then have the
app owners check their data using the app's normal checks.

```bash
# Verify R2 devices are Failed Over and accessible
symrdf -g 20 -type A query

# Confirm no unexpected devices still in Consistent/Transmitting
symrdf -g 20 -type A query | grep -v "Failed Over"
```


```text title="Expected output"
R2 Devices Status:
  Device Name       R1 Status        R2 Status        Link Status
  SymDev_001       Write Disabled   Failed Over      OK
  SymDev_002       Write Disabled   Failed Over      OK
  SymDev_003       Write Disabled   Failed Over      OK
  SymDev_004       Write Disabled   Failed Over      OK
  SymDev_005       Write Disabled   Failed Over      OK

R2 Devices Status:
  Device Name       R1 Status        R2 Status        Link Status
  (no devices in Consistent or Transmitting state)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `SYMAPI_C_DEVICE_NOT_FOUND: Device group 20 not found` | Verify the device group number with `symcfg list -g` and use the correct group ID in the `-g` parameter. |
    | `Permission denied` | Run the commands with `sudo` or ensure the user has appropriate Symmetrix administrator privileges via `symacl` configuration. |
### Failback and Replication Restoration

![Failback and Replication Restoration](../../../../../assets/srdf-a-proc-failback-and-replication-restoration.svg)

```d2
direction: down

s1: "Stop and check both arrays" {shape: rectangle}
s2: "Find the copy with the right data" {shape: rectangle}
s3: "Block writes to the other copy" {shape: rectangle}
s4: "Check the copy direction" {shape: rectangle}
s5: "Get approval and expert help" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](#before-any-srdf-change) and Dell's guide for your version** instead.

### Planned Failover via SYMCLI

![Planned Failover via SYMCLI](../../../../../assets/srdf-a-proc-planned-failover-via-symcli.svg)

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](#before-any-srdf-change) and Dell's guide for your version** instead.

### Known Issues — Failover

![Known Issues — Failover](../../../../../assets/srdf-a-proc-known-issues-failover.svg)

- **Failover refused when DSE is 100% full**: The array may block the failover operation if DSE is completely full and data has not been transmitted. Suspend the group first to stop accumulating writes, then failover.
- **R2 shows stale data at failover**: This is expected with SRDF/A — check the last completed cycle timestamp to determine the actual recovery point and communicate it to application owners.
- **Establish after failback fails with "Invalid device state"**: Ensure the restore has fully completed (pair state returns to Synchronized) before issuing the establish. Attempting establish while restore is in progress will fail.
- **Lag counter does not reset after planned failover with -establish**: After a planned failover that reverses replication, the new R1 (former R2) will show a brief lag as the first cycles are established. This is normal and should clear within 1-2 cycle periods.

---

## Incident Triage

**On alert or issue:**
1. Run `symrdf list -sid <r1_sid> -rdfg <rdf_group_number>` to identify the current pair states
2. Run `symrdf queryall -sid <r1_sid> -rdfg <rdf_group_number>` to get delta mark count, cycle time, and link state detail
3. Check SRDF/A link utilization and bandwidth — if the link is saturated, Transmit Idle is expected
4. Check the network/dark fibre/WAN path between R1 and R2 sites for outages or congestion
5. If pairs have entered Mixed state, identify which devices are inconsistent and do not activate R2 until consistency is restored or a failover decision is made
6. Escalate to DR site team if link restoration is not possible within the RPO SLA

| Symptom | Likely Cause | Action |
|---|---|---|
| Pair in Transmit Idle | Link saturation — write bandwidth exceeds SRDF/A link capacity | Check link utilization, reduce R1 write I/O during peak, or increase SRDF link bandwidth; run `symrdf queryall` to monitor delta marks |
| Delta mark count growing without bound | Link consistently under-provisioned for current write rate | Increase SRDF bandwidth, adjust cycle time, or implement write throttling on R1 |
| Pair in Mixed state | Partial consistency group inconsistency | Do NOT activate R2 — run `symrdf queryall`, identify inconsistent devices, check for link errors, attempt re-establish: `symrdf establish -sid <r1_sid> -rdfg <rdf_group_number> -type RDF/A` |
| Pair in Split state (unexpected) | Network interruption between R1 and R2 | Check inter-site network, restore connectivity, then re-establish: `symrdf resume -sid <r1_sid> -rdfg <rdf_group_number>` |
| R2 activation required (DR failover) | Production site failure | Follow DR failover runbook; activate R2: `symrdf failover -sid <r1_sid> -rdfg <rdf_group_number>` |
| Cycle time exceeding configured value | Write burst or link latency increase | Monitor cycle time via `symrdf queryall`, check inter-site latency with `ping` and `traceroute` |

---

## Query SRDF/A Group Status

Check the current state of all device pairs in an SRDF/A RDF group:

```bash
symrdf -sid <sid> -rdfg <group> query
```


```text title="Expected output"
Symmetrix ID: 000297123456789
RDF Group: 001
Local Device: 000AB
Remote Device: 000AB
Remote Symmetrix ID: 000297987654321
RDF Mode: Synchronous
Link Status: Ready
Pair State: Synchronized
Last Sync Time: 2024-01-15 14:32:18
Replication Rate: 2.5 MB/sec
Pending Writes: 0
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symrdf: Error: Invalid Symmetrix ID <sid>` | Verify the Symmetrix ID with `symcfg list` and ensure it matches your target array. |
    | `symrdf: Error: RDF group <group> not found` | Confirm the RDF group number exists on the array using `symrdf -sid <sid> list` to enumerate all configured groups. |
    | `symrdf: Error: Symmetrix not responding` | Check network connectivity to the array and verify the Symmetrix Management Console (SMC) service is running on the management station. |
The output shows each device pair, the RDF state (Synchronized, Consistent, Transmitting, Suspended), and the delta track count. Review the state column to confirm all pairs are in **Consistent** state under normal operations. High delta track counts indicate replication is falling behind.

---

## Suspend and Resume Replication

Use suspend and resume during planned maintenance to prevent delta accumulation while work is in progress.

**Suspend replication:**

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](#before-any-srdf-change) and Dell's guide for your version** instead.

**Resume replication after maintenance:**

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](#before-any-srdf-change) and Dell's guide for your version** instead.

After resuming, monitor the delta track count — it should decrease as R2 catches up. Confirm pairs return to **Consistent** state before closing the maintenance window.

---

## Perform a Planned Failover

Initiate a planned failover when the production site is available and a controlled switchover is required:

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](#before-any-srdf-change) and Dell's guide for your version** instead.

R2 becomes read/write; R1 I/O is suspended and hosts at the production site lose access to the devices. Confirm the failover completed successfully:

```bash
symrdf -sid <sid> -rdfg <group> query
```


```text title="Expected output"
Symmetrix ID: 000123456789012
RDF Group: 001
Local Device: 000_000_00A
Remote Device: 000_000_00A
Remote Symmetrix ID: 000987654321098
RDF Mode: Synchronous
Link Status: Ready
Pair State: Synchronized
Last Sync Time: 2024-01-15 14:32:18
Bytes Written: 1,234,567,890
Replication Lag: 0 ms
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symrdf: ERROR - Invalid SID <sid>` | Replace `<sid>` with a valid Symmetrix ID (e.g., `000123456789012`). |
    | `symrdf: ERROR - RDF group <group> not found` | Verify the RDF group number exists on the array using `symrdf -sid <sid> list`. |
    | `symrdf: ERROR - Symmetrix not responding` | Ensure the Symmetrix array is reachable and the Solutions Enabler daemon is running with `symcfg list`. |
Verify all pairs show **Failed Over** state before presenting R2 volumes to DR hosts.

---

## Fail Back After Recovery

After the production site is restored and the DR workload is ready to move back, re-establish normal R1→R2 async replication:

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](#before-any-srdf-change) and Dell's guide for your version** instead.

This operation resynchronises R1 from R2 and restores the original replication direction. Monitor until all pairs return to **Consistent** state and confirm production applications resume normally on R1.

---

## Add Devices to an Existing SRDF/A Group

Add new R1/R2 device pairs to an established SRDF/A group:

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](#before-any-srdf-change) and Dell's guide for your version** instead.

After adding the pairs, establish replication for the new devices:

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](#before-any-srdf-change) and Dell's guide for your version** instead.

Monitor the establish operation until the new pairs reach **Consistent** state alongside the existing group members.

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Srdf A — Health Checks](../health-checks/)
- [Srdf A — CLI Reference](../cli-reference/)
- [Srdf A — Common Issues](../../troubleshooting/common-issues/)
