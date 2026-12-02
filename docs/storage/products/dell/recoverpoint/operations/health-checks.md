---
tags:
  - dell
  - operations
---
# RecoverPoint — Health Checks

*Applies to: Dell EMC Storage*

```bash
# RecoverPoint CLI; the prompt is "RPA cluster>". Commands from Dell's RP4VMs 6.0.3 CLI Reference Guide
ssh <rpa-cluster-mgmt-ip> -l admin

# System and RPA health
get_system_status
get_rpa_states

# All groups, then one group's copies and links
get_groups
get_group_state group=<cg_name>

# Events (errors and warnings)
get_events_log

# Traffic between clusters
get_cluster_traffic_statistics
```

```d2
direction: right

run_this_routine: "Run This Routine" {shape: rectangle}
verify: "Verify" {shape: rectangle}

run_this_routine -> verify
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

Run these commands via SSH to the RPA cluster management IP each day for a complete RecoverPoint health snapshot.

1. **RPA cluster health** — confirm all RPA nodes are Online and cluster is healthy:
   ```bash
   get_system_settings
   ```
   Or review the health dashboard in Unisphere for RecoverPoint.
2. **Replication link status** — all links must show Status: Active:
   ```bash
   get_group_state output_entity=link
   ```
3. **Consistency group health** — all CGs must show Protection Status: Active:
   ```bash
   get_groups
   ```
4. **RPO compliance** — review each CG's displayed RPO lag; flag any CG reporting "RPO Violated" and escalate immediately.
5. **Journal space** — verify journal free space is above 20 % per CG:
   Check journal usage for each copy in Unisphere for RecoverPoint (classic) or the vSphere plugin (RP4VMs).
6. **Splitter connectivity** — all splitters must show Status: Connected:
   ```bash
   get_splitter_states
   ```
7. **WAN link bandwidth** — check replication throughput against link capacity; sustained >80 % utilisation requires investigation:
   ```bash
   get_group_statistics
   ```
8. **RPA firmware consistency** — confirm all RPAs in the cluster run the same firmware version:
   ```bash
   get_versions
   ```
9. **RecoverPoint alerts** — review open alerts; acknowledge known ones and investigate any new alerts:
   ```bash
   get_events_log
   ```
10. **Fan-out replication** (if configured) — verify all target copies are current within their configured RPO; flag any copy lagging beyond target.

```bash
# On each ESXi host (RP4VMs): the splitter VIB is named RP-Splitter_RPESX-00.<rp-version>
esxcli software vib list | grep -i RP-Splitter

# In the RecoverPoint CLI (ssh <rpa-cluster-mgmt-ip> -l admin):
# Confirm RPA software versions are consistent across cluster
get_versions

# Review audit log for unexpected operations (logins, image access events)
get_events_log

# Confirm DR site RPA cluster is also healthy
ssh <dr-rpa-cluster-ip> -l admin   # then run get_system_status and get_groups
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ssh: Could not resolve hostname <dr-rpa-cluster-ip>: Name or service not known` | Replace `<dr-rpa-cluster-ip>` with the actual DR RPA cluster IP address or hostname. |
    | `Permission denied (publickey,password)` | Check the user name and password. Log in with `ssh <address> -l admin` (or your own CLI user), not as `boxmgmt`, which opens the Installation Manager menu. |
---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Recoverpoint — Procedures](../procedures/)
- [Recoverpoint — CLI Reference](../cli-reference/)
- [Recoverpoint — Common Issues](../../troubleshooting/common-issues/)
