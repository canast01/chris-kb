---
tags:
  - dell
  - operations
description: "Health Checks reference covering Daily Health Check, Pre-Maintenance Health Check, Path State Verification, Port / HBA Check, Policy Verification and 2..."
---
# PowerPath — Health Checks

<div class="kb-summary">
Health Checks reference covering Daily Health Check, Pre-Maintenance Health Check, Path State Verification, Port / HBA Check, Policy Verification and 2 more sections.

*Applies to: PowerPath*
</div>

!!! danger "Don't run `powermt restore` based on this page"
    This page still needs a full review. Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt restore` **tests paths and can change them**. If a working path fails its test, the command **marks it dead**. Other paths on the same HBA and port may be marked dead too. It also tries to bring back dead storage devices. Some may be dead because of write errors that could damage data, and more writes could make that worse. On Unity, VNX and CLARiiON, it also moves LUNs to their default storage processor. It **doesn't reload saved settings**: the guide lists `powermt load` for that.

    **Don't run `restore`, `load`, `config` or `save` from this page, or run `restore` automatically at startup.** Find the cause first, and check every path and device without changing anything. Then contact the storage team and Dell support, and use Dell's guide for your version. Other versions weren't checked.

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

1. **Path status:** `powermt display dev=all` — all paths should show alive
2. **Dead paths:** `powermt display dev=all | grep -i dead` — should return empty
3. **Load balancing:** `powermt display dev=all | grep -i policy` — verify expected policy (ServiceTime, CLARiiON, etc.)
4. **Paths for each device:** use `powermt display dev=all` and check every device and path by hand. A blank result **isn't** a pass
5. **PowerPath version:** `powermt version`
6. **HBA status:** `powermt display hba_info` — all HBAs Connected
7. **Save path configuration:** `powermt save` — ensure current config is saved

## Daily Health Check

![Daily Health Check](../../../../../assets/storage-dell-powerpath-hc-daily-health-check.svg)

![Daily Health Check](../../../../../assets/storage-dell-powerpath-hc-daily-health-check.svg)

!!! warning "Diagram removed: don't use old copies"
    The diagram that was here had lost some of its labels or arrows, so it could be misleading. **Don't use saved or printed copies of it to plan or make changes.** Check the vendor's guide for your exact version instead.

| Check | Command | Notes |
|---|---|---|
| [ ] Run `powermt display dev=all` on each managed host and scan for dead paths | `powermt display dev=all` | A dead path requires investigation before the next maintenance window |
| [ ] Verify all pseudo devices show the expected number of active paths |  | Compare against the site baseline (typically 4 or 8 paths per device depending on array and fabric redundancy) |
| [ ] Confirm each array class has its default policy (co Unity/VNX/CLARiiON, so Symmetrix, ad PowerMax/PowerStore/VPLEX) | Class default |  |
| [ ] Check for devices in `pseudo` state with no backing paths | `pseudo` | This indicates a LUN that was removed at the array but not yet cleaned up on the host |
| [ ] Review host OS multipath logs for path flaps | `/var/log/messages` | Recurring path flap events indicate a marginal cable, SFP, or switch port |
| [ ] Run `powermt check_registration` on recently upgraded or newly deployed hosts | `powermt check_registration` |  |

```bash
# Show all PowerPath devices and their state
powermt display dev=all

# Show device summary (path counts, policy, state)
powermt display options

# Show path count per device
powermt display dev=all | grep -E "^Pseudo|Dead|alive"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `powermt display: ERROR: No devices found` | **Stop. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, to clear this error.** Hosts could lose access to their storage. Keep the logs, check the paths without changing anything, and contact Dell support. |

## Pre-Maintenance Health Check

![Pre-Maintenance Health Check](../../../../../assets/storage-dell-powerpath-hc-pre-maintenance-health-check.svg)

![Pre-Maintenance Health Check](../../../../../assets/storage-dell-powerpath-hc-pre-maintenance-health-check.svg)

Run these checks before any SAN maintenance or as first-response steps when a host reports I/O errors or path loss.

- [ ] `powermt display dev=all` — all paths for all pseudo devices are in `alive` state; no `dead`, `unlic`, or missing paths
- [ ] Path count per device matches the site baseline — deviations indicate a fabric, zoning, or array-side masking change
- [ ] `powermt display ports class=all` — all HBA ports show `alive`; no ports in `dead` or `inactive` state
- [ ] `powermt display options` — Each array class has its default policy (CLAROpt for Unity/VNX/CLARiiON, ADaptive for PowerMax/PowerStore, SymmOpt for Symmetrix)
- [ ] `powermt check_registration` — license is valid with a future expiry date
- [ ] `powermt version` — installed PowerPath version is within the supported matrix for the OS kernel and array firmware versions
- [ ] No recent path flap entries in `/var/log/messages` or Windows Event Log for the last 24 hours

```bash
# Display all PowerPath managed devices and path states
powermt display dev=all

# Display all HBA port states across all device classes
powermt display ports class=all

# Show current load balancing policy and PowerPath options
powermt display options

# Check PowerPath license registration status and expiry
powermt check_registration

# Show installed PowerPath version
powermt version

# Retry and restore all paths currently marked dead
powermt restore

# Display detailed path information for a specific pseudo device
powermt display dev=<pseudo-device-name>

# Rescan for new or removed devices after LUN mapping changes
powermt config
```

## Path State Verification

![Path State Verification](../../../../../assets/storage-dell-powerpath-hc-path-state-verification.svg)

![Path State Verification](../../../../../assets/storage-dell-powerpath-hc-path-state-verification.svg)

All paths should show `alive` under normal conditions:

```bash
powermt display dev=all
```

Expected output per path:
```text
============================================================
Pseudo name=hdisk3
CLARiiON/VNX id=CX300-0123 [array_name]
Logical device ID=6000144000000010012345678901234
state=alive; policy=CLAROpt; priority=1; HBA id=fcs0
============================================================
```

| Path State | Meaning | Action |
|---|---|---|
| alive | Path healthy and active | None |
| dead | Path failed or disconnected | Investigate HBA/SAN |
| standby | Path in standby (failover ready) | Normal for some policies |
| degraded | Partial path issue | Investigate urgently |

## Port / HBA Check

![Port / HBA Check](../../../../../assets/storage-dell-powerpath-hc-port-hba-check.svg)

![Port / HBA Check](../../../../../assets/storage-dell-powerpath-hc-port-hba-check.svg)

```bash
# Show HBA port status
powermt display ports

# Check every device and path by hand. Don't count lines: a failed check also counts as zero
powermt display dev=all
```


```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `powermt display: No such device` | **Stop. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, to clear this error.** Hosts could lose access to their storage. Keep the logs, check the paths without changing anything, and contact Dell support. |

## Policy Verification

![Policy Verification](../../../../../assets/storage-dell-powerpath-hc-policy-verification.svg)

![Policy Verification](../../../../../assets/storage-dell-powerpath-hc-policy-verification.svg)

```bash
# Display load balance policy per device
powermt display dev=all | grep policy
```

Expected: the class default: `CLAROpt` for Unity, VNX and CLARiiON, `SymmOpt` for Symmetrix, `ADaptive` for PowerMax, PowerStore and VPLEX.

## Health Summary Table

| Check | Expected | Action if Not Met |
|---|---|---|
| Path state | All alive | Restore paths; check HBA/SAN |
| Path count | ≥ 2 per device | Investigate missing paths |
| Policy | The class default: CLAROpt (Unity, VNX, CLARiiON), SymmOpt (Symmetrix), ADaptive (PowerMax, PowerStore, VPLEX) | Set it per class, for example `powermt set policy=co class=unity` |
| Devices listed | All LUNs present | Check zoning and host registration |

---

## Host Validation

![Host Validation](../../../../../assets/storage-dell-powerpath-hc-host-validation.svg)

![Host Validation](../../../../../assets/storage-dell-powerpath-hc-host-validation.svg)

Validate PowerPath installation and path configuration after host provisioning or changes.

### Check PowerPath Version

![Check PowerPath Version](../../../../../assets/storage-dell-powerpath-hc-check-powerpath-version.svg)

```bash
# Linux
powermt version

# Windows (PowerShell or cmd)
powermt version
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `powermt: error opening /dev/emcpower: No such file or directory` | **Stop. Don't restart PowerPath or reload anything.** Hosts could lose access to their storage. Keep the logs and contact Dell support. |

### Verify PowerPath is Running

![Verify PowerPath is Running](../../../../../assets/storage-dell-powerpath-hc-verify-powerpath-is-running.svg)

```bash
# Linux — check PowerPath daemon
/etc/init.d/PowerPath status
# or
systemctl status PowerPath

# Windows
sc query EMCPower
```

### Device Discovery

![Device Discovery](../../../../../assets/storage-dell-powerpath-hc-device-discovery.svg)

```bash
# Rescan for new devices
powermt config

# Check device list
powermt display dev=all
```

### Path Count Validation

![Path Count Validation](../../../../../assets/storage-dell-powerpath-hc-path-count-validation.svg)

For each device, confirm expected path count (typically 2 or 4 per LUN):

```bash
powermt display dev=all
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `powermt: error: No devices found` | Verify that PowerPath-managed storage devices are configured and that the PowerPath service is running with `systemctl status powermt`. |

Count `alive` paths per pseudo device. Compare against expected path count from the storage array zoning design.

### Host Registration on Array

![Host Registration on Array](../../../../../assets/storage-dell-powerpath-hc-host-registration-on-array.svg)

Ensure the host is registered on the array (PowerMax/VNX/Unity) with the correct initiators:

- Check via array management console that all HBA WWNs/iSCSI IQNs are registered
- Confirm LUN masking to the correct host or host group

### After OS Reboot Validation

![After OS Reboot Validation](../../../../../assets/storage-dell-powerpath-hc-after-os-reboot-validation.svg)

```bash
# Confirm PowerPath loaded and devices are present
powermt display dev=all

# Confirm no dead paths after reboot
powermt display dev=all | grep -i dead

# Restore paths if needed
powermt restore
```

### Multipath Conflict Check (Linux)

![Multipath Conflict Check (Linux)](../../../../../assets/storage-dell-powerpath-hc-multipath-conflict-check-linux.svg)

Ensure `multipathd` is disabled when using PowerPath — running both simultaneously causes conflicts:

```bash
systemctl status multipathd
# Should be inactive/disabled when PowerPath is in use
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `● multipathd.service - Device-Mapper Multipath Device Controller Active: active (running)` | **Stop. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, to clear this error.** Hosts could lose access to their storage. Keep the logs, check the paths without changing anything, and contact Dell support. |

### Validation Checklist

![Validation Checklist](../../../../../assets/storage-dell-powerpath-hc-validation-checklist.svg)

| Check | Command | Expected |
|---|---|---|
| PowerPath running | `systemctl status PowerPath` | Active |
| All devices visible | `powermt display dev=all` | All LUNs listed |
| No dead paths | `grep dead` output | 0 dead paths |
| Path count correct | Count `alive` per device | Matches design |
| multipathd disabled | `systemctl status multipathd` | Inactive |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Powerpath — Procedures](../procedures/)
- [Powerpath — CLI Reference](../cli-reference/)
- [Powerpath — Common Issues](../../troubleshooting/common-issues/)
