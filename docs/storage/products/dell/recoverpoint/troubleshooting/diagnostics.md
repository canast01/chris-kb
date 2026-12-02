---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "RecoverPoint diagnostic commands: RPA health, consistency group state, journal utilization, splitter status, and support bundle collection via SSH CLI and..."
---
# RecoverPoint — Diagnostics

<div class="kb-summary">
RecoverPoint diagnostic commands: RPA health, consistency group state, journal utilization, splitter status, and support bundle collection via SSH CLI and the management web interface.

*Applies to: Dell RecoverPoint 5.x / 6.x*
</div>
![RecoverPoint — Diagnostics](../../../../../assets/storage-dell-recoverpoint-troubleshooting-diagnostics.svg)

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_check_overall_system_status: "Step 1 — Check overall system status" {shape: rectangle}
step_2_check_consistency_group_state: "Step 2 — Check consistency group states" {shape: rectangle}
step_3_check_journal_utilization_and: "Step 3 — Check journal utilization and lag" {shape: rectangle}
step_4_check_network_connectivity_be: "Step 4 — Check network connectivity between sites" {shape: rectangle}
step_5_check_splitter_status: "Step 5 — Check splitter status" {shape: rectangle}
step_6_collect_support_bundle: "Step 6 — Collect support bundle" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_check_overall_system_status: investigate
symptom -> step_2_check_consistency_group_state: investigate
symptom -> step_3_check_journal_utilization_and: investigate
symptom -> step_4_check_network_connectivity_be: investigate
symptom -> step_5_check_splitter_status: investigate
symptom -> step_6_collect_support_bundle: investigate
step_1_check_overall_system_status -> resolution
step_2_check_consistency_group_state -> resolution
step_3_check_journal_utilization_and -> resolution
step_4_check_network_connectivity_be -> resolution
step_5_check_splitter_status -> resolution
step_6_collect_support_bundle -> resolution
```

## Before you begin

- **Access:** SSH to the RecoverPoint management IP as `admin`; or log in to the RecoverPoint management web UI
- **Gather first:** which consistency group is affected, current RPO lag values, and the exact error shown in the management web UI
- **Scope:** confirm whether the issue affects a single CG, all CGs at one cluster, or all CGs across both clusters
- **Do not fail over:** do not initiate image access or failover without confirming the root cause — image access on a CG breaks the active replication link for that group
- **Logging:** run each diagnostic command and save the output before calling Dell support

---

## Step 1 — Check overall system status

```bash
# SSH to the RecoverPoint management appliance
ssh admin@<rpa-management-ip>

# System-wide health summary
get_system_status

# Check active alerts
get_events_log

# Check each RPA appliance health
get_rpa_states
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Connection refused — check that the RecoverPoint management appliance is powered on and SSH is enabled on port 22.` | Verify network connectivity and appliance status with `ping <rpa-management-ip>` first. |
    | `Authentication failed for user admin` | Confirm credentials with your RecoverPoint administrator or reset the admin password via the appliance console. |
    | `RPA-02 STATUS: Unreachable — communication error` | Check network connectivity between management appliance and RPA-02, and verify no firewall rules are blocking the replication network. |
**If output shows:**
- The system status shows an error → check `get_events_log` for the specific fault
- One RPA offline → check ESXi host where the RPA VM runs; verify power state and datastore access
- `Connectivity ERROR` between RPAs → network issue between sites; proceed to Step 4

---

## Step 2 — Check consistency group states

```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
# List all CGs and their current state
get_groups
# Healthy state: Protection State = Active
# Problem states: Paused, Error, Initializing, Image Access

# Detailed state for a specific CG
get_group_state group=<cg-name>
# Shows: R/W state per copy, journal utilization %, current lag, last bookmark time

# If the CG is in Error state — look for the error string in output
# Common errors:
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Journal utilization > 80%` | Increase journal size on the RPA or reduce write rate to the protected volume by identifying and throttling heavy workloads. |
    | `Splitter connectivity lost` | Verify the hypervisor/array splitter is running and has network connectivity to the RPA by checking splitter logs and restarting the splitter service if needed. |
    | `Link communication error` | Check network connectivity between sites using `ping` and `traceroute` to the DR site IP, and verify firewall rules allow RPA replication ports (typically 7105-7110). |
**Decision flow:**
- `Active` with high lag → proceed to journal and link diagnostics (Steps 3–4)
- `Paused` → identify who paused it; check for maintenance windows; resume only after confirming data is consistent
- `Error` → get the full error string and match to Common Issues
- `Initializing` → monitor sync progress with `get_group_statistics`

---

## Step 3 — Check journal utilization and lag

```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
# Journal statistics for a specific CG
get_group_statistics group=<cg-name>
# Key fields to review:

# Review each CG row for utilization; highlight any > 50%
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Journal statistics unavailable - replication not initialized` | Initialize replication for the CG or wait for the initial snapshot to complete before querying journal stats. |
    | `Connection timeout: unable to reach RecoverPoint management interface` | Confirm network connectivity to the RecoverPoint appliance IP and verify credentials with `connect <rp-ip>`. |
**If journal utilization is high (> 60%):**
1. Check if host I/O to the production LUNs is abnormally elevated
2. Check WAN link bandwidth in Step 4 — journal drains to DR over the replication link
3. Check RPA CPU utilization in `get_rpa_states` — if > 80%, RPA may not be processing the journal fast enough

---

## Step 4 — Check network connectivity between sites

```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
# Network connectivity between clusters
get_group_state output_entity=link

# Check replication link bandwidth and quality
get_cluster_traffic_statistics
# Key fields:

# Lists reachability of each RPA node from every other RPA node in the cluster pair
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to retrieve network status — connection timeout` | Verify network connectivity to the RPA management interface and confirm firewall rules allow port 9443 between clusters. |
    | `Packet Loss: 2.3% detected on replication link` | Check for congested network interfaces, duplex mismatches, or faulty cables; consider reducing replication load or increasing link bandwidth. |
    | `RPA Node prod-rpa-02-node2 → prod-rpa-01-node1: UNREACHABLE` | Verify the unreachable node is online, check routing tables, and confirm no network ACLs are blocking inter-cluster traffic on port 9898. |
**If connectivity is degraded:**
- Contact the network team to check the WAN link quality between sites
- Verify QoS policy is applying the correct priority to RecoverPoint replication traffic

---

## Step 5 — Check splitter status

```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
# Splitter health from the RPA CLI
get_splitter_states
# Lists each splitter by name, type (vRPA / array), and connectivity state
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Permission denied` | Log in to the CLI as `admin` or your own CLI user. The `boxmgmt` user opens the Installation Manager menu, not the CLI. |
**If a vSphere splitter shows "Disconnected":**
1. Check network from RPA to ESXi management interface (TCP 7225)
2. On the ESXi host, verify the splitter VIB is installed:
   - vCenter → Hosts → `<host>` → Configure → Software → Installed VIBs → search for `rp`

**For array-based splitters:** check the splitter state with `get_splitter_states` and the array's own tools. RecoverPoint doesn't use SRDF between production and journal volumes, so `symrdf` doesn't check them.
---

## Step 6 — Collect support bundle

```bash
# Collect logs in Unisphere for RecoverPoint: Admin > System Analysis Tools > Collect System Information
ssh admin@<rpa-management-ip>
# Output file path is displayed after collection completes

# Method 2: Web UI
# Navigate to RecoverPoint Management UI → Administration → Support → Collect Support Bundle
# Click "Collect" → download the ZIP when complete
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Permission denied (publickey,password)` | Verify SSH credentials and ensure the admin user exists on the RPA management interface with correct network connectivity. |
    | `No such file or directory` | Confirm the RPA management IP address is correct and the support bundle collection completed successfully before attempting SCP download. |
    | `Disk quota exceeded` | Ensure `/tmp/` has at least 500 MB free space or specify an alternate download destination with sufficient capacity. |
---

## Log locations

| Component | Path / Location | What to look for |
|---|---|---|
| RPA system log | Support bundle: `rp-system.log` | Connectivity errors, journal overflow events |
| vRPA service log | Support bundle: `vrpa-service.log` | Splitter communication errors |
| RecoverPoint events | Management UI → Events | Alerts with severity WARNING or ERROR |
| ESXi host log | ESXi: `/var/log/vmkwarning.log` | VIB/filter errors for the RP splitter |

---

## Quick all-in-one diagnostic snapshot

```bash
# Run from your workstation — saves output for SR attachment
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
get_system_status
get_events_log
get_groups
get_rpa_states
get_splitter_states
# Copy the results into the SR. Collect logs in Unisphere: Admin > System Analysis Tools > Collect System Information
```

```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ssh: Could not resolve hostname <rpa-mgmt-ip>` | Replace `<rpa-mgmt-ip>` with the actual RecoverPoint management IP address (e.g., 192.168.10.45). |
    | `Permission denied (publickey,password)` | Check the user name and password. Log in with `ssh <address> -l admin` (or your own CLI user), not as `boxmgmt`, which opens the Installation Manager menu. |
    | `get: command not found` | Ensure you are connecting to a RecoverPoint Appliance management interface; these commands only work on the RPA CLI, not standard Linux shells. |
---

## See also

- [RecoverPoint — Common Issues](../common-issues/)
- [RecoverPoint — Escalation](../escalation/)
- [RecoverPoint — Health Checks](../../operations/health-checks/)

## Verify resolution

- `get_groups` shows all CGs in `Active` state
- `get_group_statistics` shows production and remote journal utilization below 30%
- RPO lag values are within the configured RPO threshold for each CG
- `get_events_log` shows no new errors
- Monitor CG state for 15 minutes to confirm no re-occurrence
