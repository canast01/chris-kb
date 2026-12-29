---
tags:
  - dell
  - operations
description: "Daily RecoverPoint checks: appliances, splitters, links, groups, delay and how far back you can recover."
---
# RecoverPoint — Health Checks

<div class="kb-summary">
Daily checks that show whether you could recover today, and how far back.

*Applies to: RecoverPoint 5.x. Check the commands in the guide for your version*
</div>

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
direction: down
sys: "RPAs and splitters up?"
lnk: "Links between sites up?"
grp: "Every group on the list replicating?"
lag: "Delay within the agreed limit?"
old: "Can you go back far enough?"
act: "Any no: find the cause today"
sys -> lnk -> grp -> lag -> old -> act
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
4. **Delay (lag)** — compare each group with its agreed limit (RPO). Find out why any group is over it.
5. **How far back you can go** — check that the oldest moment is as old as you agreed. **A full journal is normal**, so its fill level alone proves nothing:
   Check the protection window for each copy in Unisphere for RecoverPoint (classic) or the vSphere plugin (RP4VMs).
6. **Splitter connectivity** — all splitters must show Status: Connected:
   ```bash
   get_splitter_states
   ```
7. **Link between sites** — compare the traffic with what the link can carry, at the busiest time:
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
    | `Permission denied (publickey,password)` | Check the user name and password. Log in with `ssh <address> -l admin` (or your own CLI user), not as `boxmgmt`, which opens the Installation Manager menu. |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Recoverpoint — Procedures](procedures.md)
- [Recoverpoint — CLI Reference](cli-reference.md)
- [Recoverpoint — Common Issues](../troubleshooting/common-issues.md)
