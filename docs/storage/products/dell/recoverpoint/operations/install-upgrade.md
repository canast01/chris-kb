---
tags:
  - dell
  - operations
description: "RecoverPoint install and upgrade: Deployment Manager upgrade workflow, quiesce consistency groups before upgrade, cluster rolling upgrade, and post-upgrade health..."
---
# RecoverPoint — Install & Upgrade

<div class="kb-summary">
RecoverPoint install and upgrade: Deployment Manager upgrade workflow, quiesce consistency groups before upgrade, cluster rolling upgrade, and post-upgrade health validation.

*Applies to: RecoverPoint 5.x*
</div>
![RecoverPoint — Install & Upgrade](../../../../../assets/storage-dell-recoverpoint-operations-install-upgrade.svg)

> Part of the [RecoverPoint](../index.md) > [Operations](index.md) reference.

Dell RecoverPoint (RP/CL) provides continuous data protection and replication using dedicated RecoverPoint Appliances (RPAs) at each site. This page covers physical RPA deployment, cluster configuration, all splitter types, the upgrade procedure, and post-upgrade validation.

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Version Matrix

The version matrix that was here wasn't from a Dell source. Check supported versions in Dell's RecoverPoint Simple
Support Matrix and the release notes for your version.

Always verify the compatibility matrix in the Dell Simple Support Matrix (SSM) tool before planning any upgrade.

---

## Architecture Overview

![Architecture Overview](../../../../../assets/storage-dell-recoverpoint-operations-install-upgrade-mermaid-svg.svg)

---

## Splitter Types

RecoverPoint uses a write-splitter to intercept host I/O and send a copy to the RPA for journal-based replication. Three splitter architectures are supported:

### Array-Based Splitter (PowerMax / Unity / VNX)

The array firmware natively splits writes inside the storage controller. No host-side software is required.

| Array | Splitter Type | Configuration Method |
|---|---|---|
| Dell PowerMax | Embedded SRDF/RP splitter (microcode) | Enabled via PowerMax Service; zone RPAs to array |
| Dell Unity | Embedded splitter | Enabled in Unity management via RecoverPoint registration |
| Dell VNX/VNXe | Embedded CLARiiON splitter | Enabled via Navisphere; legacy — EOS |
| Dell SC Series | Embedded splitter | Enabled via Dell Storage Manager |

**PowerMax array-based splitter workflow:**

```text
1. RPAs zoned to PowerMax fabric zone.
2. RPA WWNs added to a storage group via Unisphere.
3. RecoverPoint Deployment Manager registers the array.
4. PowerMax microcode activates the RP splitter for designated volumes.
5. No host agent or driver changes required.
```

### VPLEX-Based Splitter

Used when hosts access storage through VPLEX (the VPLEX director intercepts the write and forwards a copy to the RPA cluster).

!!! warning "Diagram removed: don't use old copies"
    The diagram that was here had lost some of its labels or arrows, so it could be misleading. **Don't use saved or printed copies of it to plan or make changes.** Check the vendor's guide for your exact version instead.

Key VPLEX splitter requirements:

- VPLEX GeoSynchrony 6.0 or later recommended
- RPAs must be in a dedicated VPLEX initiator group
- VPLEX virtual volumes (not backend volumes) are the RP source volumes
- VPLEX splitter is configured automatically when the RPA cluster discovers the VPLEX management station

```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
# Check splitter states in the RecoverPoint CLI
get_splitter_states
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to connect to splitter splitter-vplex-01.prod.local - Connection timeout` | Verify network connectivity and that the VPLEX splitter is powered on and reachable from the RecoverPoint appliance. |
!!! warning "VPLEX Splitter Auto-Attach"
    VPLEX splitters attach to all eligible RPA clusters automatically when zoning and masking are configured. Verify that only the intended RPA clusters are attached to avoid unexpected replication paths.

### Host-Based Splitter (RP4VM — ESXi)

Used with RecoverPoint for Virtual Machines. A kernel module (VIB) installed on each ESXi host acts as the splitter, intercepting VMDK-level writes.

| Component | Location | Notes |
|---|---|---|
| Splitter and JAM VIBs | Each ESXi host | Installed automatically when the ESX cluster is registered with a vRPA cluster |
| vRPA cluster | VMware cluster as VMs | 2–4 vRPAs per cluster |

In RP4VMs the splitter is installed for you. When an ESX cluster is registered with a vRPA cluster, RecoverPoint
installs a splitter on every ESXi host in it, and pauses replication for the relevant VMs while it does (Dell's RP4VMs
6.0.3 plugin guide). The manual VIB install and REST "trust" call that were here aren't in Dell's guides.

Check that a host has the splitter:

```bash
# On the ESXi host: the splitter VIB is named RP-Splitter_RPESX-00.<rp-version> (Dell KB 000225918)
esxcli software vib list | grep -i RP-Splitter
```

```text title="Expected output"
(One line for the RP-Splitter VIB, with its version. The exact text depends on your RecoverPoint and ESXi versions.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | No RP-Splitter line | The host isn't in a registered ESX cluster, or the install failed. Check the cluster's registration in the RecoverPoint plugin, and see Dell KB 000225918. |
    | `VIB signature verification failed` | **Don't add `--no-sig-check` to get past it.** It skips the VIB signature check. Dell gives it only as a Secure Boot workaround for one release (5.3.4.1 on vSphere 8). Check the VIB's source and ask Dell Support. |

---

## Consistency Group Configuration

After splitters are configured, create Consistency Groups (CGs) to define what is replicated and how:

```text
1. Unisphere for RecoverPoint → Add Consistency Group
2. Name: CG-<app>-<source-site>-<target-site> (e.g., CG-ORACLE-DC1-DC2)
3. Replication set: select source volumes (PowerMax LUNs or vRPA VMDKs)
4. Add target copy: select target site cluster and target volumes
5. Journal: assign pre-created journal volume(s) at both source and target
6. Replication mode: CDP (synchronous) or CRR/CLR (asynchronous)
7. RPO target: set in seconds (0 for CDP; 30–900 seconds for async)
8. Enable CG — verify state transitions to "Enabled / Replicating"
```

---

## Upgrade Procedure

### Pre-Upgrade Checklist

- [ ] Review target version release notes for known issues
- [ ] Confirm splitter compatibility matrix for target RP version against array microcode
- [ ] Verify all CGs are in `Enabled` / `Active` / `Replicating` state — no degraded CGs
- [ ] Collect system information first: **Admin > System Analysis Tools > Collect System Information**
- [ ] Verify journal is not full (< 80% utilisation on all journals)
- [ ] Open Dell Support case for upgrade supervision
- [ ] Download upgrade ISO from Dell Support (dell.com/support)
- [ ] Notify application owners of the maintenance window
- [ ] Confirm WAN bandwidth is not saturated (replicated backlog = 0)

```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
# Pre-upgrade health checks
get_system_status
get_groups
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to connect to cluster — Connection refused on port 7225` | Verify the RecoverPoint cluster is running and accessible; check network connectivity and firewall rules for the management port. |
### Rolling Upgrade Sequence

Classic RecoverPoint is installed and upgraded with **RecoverPoint Deployment Manager**, a standalone package of UI
tools. Dell's release notes say to use its latest release for upgrading RPA clusters. The upgrade steps that were
here named an installer that isn't in Dell's documents.

1. Read the release notes and Dell's support matrix for the target version.
2. Run the upgrade in Deployment Manager and follow its wizard and Dell's upgrade guide for your version.
3. After each RPA cluster, check that every group is replicating normally.
4. Upgrade the splitters after the RPA clusters.

For RP4VMs, upgrade the vRPA clusters first, then the splitter and JAM VIBs (Dell's RP4VMs 6.0.3 plugin guide).

!!! note "Splitter Upgrade Sequence"
    Upgrade the RPA clusters **before** the splitters. Check Dell's support matrix for the splitter versions that
    each RecoverPoint version supports.

### Splitter Upgrade

**Array-based (PowerMax):** The splitter is embedded in the array microcode. It updates automatically when the PowerMaxOS is upgraded. No manual step is required, but verify RPA-to-array connectivity after the array upgrade.

**VPLEX-based:** Upgrade the GeoSynchrony code as a separate VPLEX upgrade. Coordinate with the VPLEX upgrade window.

**Host-based (RP4VMs):** upgrade the splitter and JAM VIBs after the vRPA clusters, as Dell's RP4VMs installation and
upgrade guide for your version describes. The VIB is named `RP-Splitter_RPESX-00.<rp-version>` (Dell KB 000225918).
Don't use `--no-sig-check` unless Dell Support tells you to: it skips the VIB signature check.

!!! warning "Minimum Splitter Redundancy"
    Keep at least 2 ESXi hosts per cluster with a working splitter active at all times. Single-host splitter maintenance is safe only if at least one other host in the cluster still has an active splitter.

---

## Post-Upgrade Validation

```bash
ssh <rpa-cluster-mgmt-ip> -l admin   # RecoverPoint CLI; the prompt is "RPA cluster>"
# 1. Verify RPA software versions
get_versions

# 2. Check cluster health
get_system_status

# 3. List all CGs and confirm state
get_groups



# 6. Confirm splitter connectivity
get_splitter_states
```


```text title="Expected output"
(The output depends on your RecoverPoint version. See Dell's CLI reference guide for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: RPA cluster unreachable` | verify network connectivity to the RPA management IP and confirm firewall rules allow port 7225. |
    | `WARNING: Journal utilization above 85% on Journal 2` | increase journal size or reduce replication load to prevent RPO violations. |
Validation checklist after upgrade:

- [ ] All RPA nodes show correct new software version
- [ ] All CGs in `Enabled` / `Replicating` state
- [ ] No CG in `Paused`, `Initializing`, or `Error` state
- [ ] All splitters show `Connected` status
- [ ] RPO compliance restored on all Tier 1 CGs (verify in Unisphere for RecoverPoint dashboard)
- [ ] No active alerts in Unisphere for RecoverPoint
- [ ] Run test image access on at least one Tier 1 CG to confirm failover image is recoverable

To test a copy, select **Recovery > Test a Copy**, and finish with **Recovery > Manage Recovery > Finish Testing**.

---

## Refresh Planning

- Hardware RPA appliances (PowerEdge-based) follow a 5-year refresh cycle aligned with Dell hardware support timelines.
- Plan RP upgrades alongside PowerMax / Unity microcode upgrades to keep splitter compatibility current.
- Track EOL dates in the CMDB with a 12-month lead time for refresh project initiation.
- For RP/CL: Dell publishes the RecoverPoint hardware end-of-life notices via the Dell Lifecycle Policy pages.

| Hardware Generation | Typical EOSL | Action |
|---|---|---|
| Gen 5 RPA (R630-based) | 2024 | Replace immediately if still in service |
| Gen 6 RPA (R640-based) | ~2027 | Plan replacement by 2026 |
| Gen 7 RPA (R650-based) | ~2029 | Current recommendation for new deployments |

---

## Compatibility References

- Dell RecoverPoint compatibility matrix: [Dell Simple Support Matrix](https://elabnavigator.dell.com/eln/elnHomeSSM)
- RP4VM installation and deployment guide: dell.com/support → RecoverPoint for Virtual Machines
- SRA version compatibility (if SRM integration is in use): verify via VMware Compatibility Guide

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Recoverpoint — Procedures](../procedures/)
- [Recoverpoint — Health Checks](../health-checks/)
- [Recoverpoint — Deploy](../../deploy/)
