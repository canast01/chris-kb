---
tags:
  - dell
  - operations
description: "Commonly used powermt commands for managing Dell PowerPath multipathing on Linux and Windows hosts. PowerPath is a multipathing driver — it sits between..."
---
# PowerPath — CLI Reference

<div class="kb-summary">
Commonly used `powermt` commands for managing Dell PowerPath multipathing on Linux and Windows hosts. PowerPath is a multipathing driver — it sits between the OS and the storage array, managing multiple physical paths to each disk to ensure high availability and load balancing.

*Applies to: PowerPath*
</div>

!!! danger "Don't run `powermt restore` based on this page"
    This page still needs a full review. Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt restore` **tests paths and can change them**. If a working path fails its test, the command **marks it dead**. Other paths on the same HBA and port may be marked dead too. It also tries to bring back dead storage devices. Some may be dead because of write errors that could damage data, and more writes could make that worse. On Unity, VNX and CLARiiON, it also moves LUNs to their default storage processor. It **doesn't reload saved settings**: the guide lists `powermt load` for that.

    **Don't run `restore`, `load`, `config` or `save` from this page, or run `restore` automatically at startup.** Find the cause first, and check every path and device without changing anything. Then contact the storage team and Dell support, and use Dell's guide for your version. Other versions weren't checked.

![PowerPath — CLI Reference](../../../../../assets/storage-dell-powerpath-operations-cli-reference.svg)

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Status & Devices

```d2
direction: down

o: "Host application" {shape: rectangle}
p: "PowerPath\none pseudo device" {shape: rectangle}
a: "HBA 0" {shape: rectangle}
b: "HBA 1" {shape: rectangle}
fa: "Fabric A" {shape: rectangle}
fb: "Fabric B" {shape: rectangle}
s: "Array\nseveral ports" {shape: cylinder}

o -> p
p -> a
p -> b
a -> fa
b -> fb
fa -> s: "paths 1 and 2"
fb -> s: "paths 3 and 4"
```

The first commands to run when checking on PowerPath. `powermt display` shows you all the storage devices and whether their paths are healthy. Dead paths mean some redundancy is lost — you need to investigate.

```bash
# Overall summary — all devices and path states
powermt display

# Path summary per device (compact view)
powermt display options

# Display dead paths only (should be empty in a healthy system)
powermt display dead

# Display PowerPath version
powermt version

# Display license registration
powermt display reg

# Show all devices with full path detail
powermt display dev=all

# Single device detail
powermt display dev=emcpower<n>
powermt display dev=emcpower<n>a

# Logical device info
powermt display ldev

# Filter by storage class
powermt display class=clariion
powermt display dev=all class=symm
powermt display class=vplex
```


```text title="Expected output"
(The output depends on your PowerPath version and arrays. See Dell's PowerPath CLI reference for your version.)
```

---

## Paths

A path is one physical route from the server's HBA port to a storage array port. PowerPath manages multiple paths per device — if one path fails, I/O automatically continues on surviving paths. These commands let you check, restore, and test paths.

### Path Status

```bash
# All devices with all path states
powermt display dev=all

# Check every device and path by hand. Don't count lines: a failed check also counts as zero
powermt display dev=all

# Check every device and path by hand. Don't count lines: a failed check also counts as zero
powermt display dev=all

# Show only dead paths
powermt display dead
```


```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

### Path State Values

| State | Meaning |
|---|---|
| `alive` | Path healthy and in use |
| `dead` | Path failed — I/O not sent on this path |
| `failed` | Path HBA or connection failure |
| `unlic` | Path exists but PowerPath license does not cover it |
| `sdsf` | Standby path (used when primary paths fail) |

### Restore and Recover Paths


!!! danger "Commands that can remove paths were taken out"
    Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt check` **offers to remove dead paths**, so it isn't a read-only check. Where apps can use native paths, it can cause **data loss or make data unavailable**. The guide also says not to use its `force` option in production. `powermt remove` removes paths, and removing a device's last path interrupts access to its data. `powermt remove dead` isn't in the guide's syntax.

    Don't remove or change any paths. Use PowerPath's display commands and the switch and array tools to find the cause. Then contact the storage team and Dell support, and use Dell's guide for your version. The safety advice is general guidance, not a Dell procedure. Other versions weren't checked.

### Manual Path Failover Test (HBA)

```bash
# Disable all paths through one HBA (testing/maintenance). Check that other HBAs carry the I/O first
powermt disable hba=<hba#>

# Enable the HBA's paths again
powermt enable hba=<hba#>
```

### Path Detail

```bash
# Full detail for one device including each path's I/O stats
powermt display dev=emcpower0

# With port info
powermt display dev=emcpower0 port

# Confirm ALUA active-optimized paths
powermt display dev=emcpower0 | grep -E "State|ALUA"

# Verify expected number of paths per device
powermt display dev=all | awk '/emcpower/{d=$1;c=0} /alive/{c++} /^$/{if(d) print d" "c; d=""}'
```

### Common Path Issues

| Issue | Likely Cause | Fix |
|---|---|---|
| Dead paths on all HBAs | SAN switch or array port issue | Check zoning and array port health |
| Dead paths on one HBA | HBA failure or cable/SFP | Replace HBA or cable |
| Paths not auto-recovering | `powermt restore` needed | Run `powermt restore` after SAN fix |
| New LUNs not visible | No rescan | Run `powermt config` |
| Unbalanced path I/O | Wrong policy | `powermt set policy=co class=unity` |

---

## HBA Ports

HBA (Host Bus Adapter) ports are the server-side physical connections into the SAN fabric. Each HBA port has a WWN (World Wide Name) — a unique address used for SAN zoning. These commands show which HBA ports are in use and their connection state.

```bash
# Show all HBA ports and their status
powermt display hba

# Detailed per-port info
powermt display hba=<hba_id>

# Show all paths (initiator → target → device)
powermt display port

# Show paths for a specific device
powermt display dev=<device_id> port

# Show only failed/dead paths
powermt display hba | grep -i dead
powermt display port | grep -i dead
```

### Path Statistics

```bash
# Per-path state and queued I/Os
powermt display dev=all

```


```text title="Expected output"
(The output depends on your PowerPath version and arrays. See Dell's PowerPath CLI reference for your version.)
```

### HBA Port to WWPN Mapping

```bash
# On Linux — map HBA port to WWPN via /sys
cat /sys/class/fc_host/host*/port_name

# On Windows — list HBA WWPNs via WMI
Get-WmiObject -Namespace "root\WMI" -Class "MSFC_FCAdapterHBAAttributes" |
    Select-Object NodeWWN, PortWWN

# Via hbanyware (Emulex/Broadcom HBA utility)
hbacmd listhbas
hbacmd hbaattrib <HBA_WWN>
```

### PowerPath Quick Reference

| Task | Command |
|---|---|
| Show all devices | `powermt display dev=all` |
| Show HBA ports | `powermt display hba` |
| Show port details | `powermt display port` |
| Check path load | `powermt display dev=all` |
| Save configuration | `powermt save` |
| Restore configuration | `powermt restore` |
| Check PowerPath version | `powermt version` |
| Check PowerPath service | `systemctl status PowerPath` (Linux) |

### Troubleshooting Dead Paths


!!! danger "Commands that can remove paths were taken out"
    Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt check` **offers to remove dead paths**, so it isn't a read-only check. Where apps can use native paths, it can cause **data loss or make data unavailable**. The guide also says not to use its `force` option in production. `powermt remove` removes paths, and removing a device's last path interrupts access to its data. `powermt remove dead` isn't in the guide's syntax.

    Don't remove or change any paths. Use PowerPath's display commands and the switch and array tools to find the cause. Then contact the storage team and Dell support, and use Dell's guide for your version. The safety advice is general guidance, not a Dell procedure. Other versions weren't checked.

---

## Load Balancing & Policies

PowerPath distributes I/O across available paths using a configurable load balancing policy. The right policy depends on the storage array type. For Dell EMC arrays, `co` (CLARiiON Optimized) is the default and recommended setting — it uses ALUA to prefer the owning storage processor's paths.

### Available Policies

| Policy | Code | Description |
|---|---|---|
| CLARiiON Optimized | `co` | Default for Dell EMC arrays — uses active-optimized paths first |
| Round Robin | `rr` | Distributes I/O evenly across all active paths |
| Adaptive | `ad` | Load-based selection — switches to least-loaded path |
| No Redirect | `nr` | Uses first active path only (no load balancing) |
| Single Initiator | `si` | Pins I/O to a single HBA port |

### View Current Policy

```bash
# Policy for a specific device
powermt display dev=emcpower0 | grep -i policy

# Policy for all devices
powermt display dev=all | grep -i policy
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `grep: (standard input) is empty` | **Stop. A blank result isn't a pass.** Check the device name with PowerPath's display commands. If any are missing, contact the storage team. |

### Set Policy

```bash
# Set policy on a specific device
powermt set policy=co dev=emcpower0

# Set policy across all devices of a specific class
powermt set policy=co class=unity class=clariion
powermt set policy=rr dev=all class=symm

# Set policy globally
powermt set policy=co class=unity

# Save after changing policy (persists across reboots)
powermt save
```


```text title="Expected output"
(The output depends on your PowerPath version and arrays. See Dell's PowerPath CLI reference for your version.)
```

### Recommended Policies by Array

| Array | Recommended Policy |
|---|---|
| PowerMax / VMAX | `co` (CLARiiON Optimized) |
| PowerStore | `co` |
| Unity | `co` |
| Non-Dell arrays | `rr` (Round Robin) |

### Verifying Load Distribution

```bash
# Check path I/O statistics
powermt display dev=emcpower0 | grep -E "Bytes|I/Os"

# Full device detail with path stats
powermt display dev=emcpower0 port
```

### Troubleshooting Uneven Load

```bash
powermt display dev=all | grep policy
powermt restore
powermt save
```

---

## Configuration & Checks

These commands manage the PowerPath configuration file, validate the current setup, and let you add or remove devices after SAN changes. Always save after making changes so they persist across reboots.


!!! danger "Commands that can remove paths were taken out"
    Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt check` **offers to remove dead paths**, so it isn't a read-only check. Where apps can use native paths, it can cause **data loss or make data unavailable**. The guide also says not to use its `force` option in production. `powermt remove` removes paths, and removing a device's last path interrupts access to its data. `powermt remove dead` isn't in the guide's syntax.

    Don't remove or change any paths. Use PowerPath's display commands and the switch and array tools to find the cause. Then contact the storage team and Dell support, and use Dell's guide for your version. The safety advice is general guidance, not a Dell procedure. Other versions weren't checked.

---

## Windows PowerPath

On Windows, `powermt` runs from PowerShell or CMD after the PowerPath service and driver are installed. The commands are largely the same as Linux with some Windows-specific additions.


!!! danger "Commands that can remove paths were taken out"
    Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt check` **offers to remove dead paths**, so it isn't a read-only check. Where apps can use native paths, it can cause **data loss or make data unavailable**. The guide also says not to use its `force` option in production. `powermt remove` removes paths, and removing a device's last path interrupts access to its data. `powermt remove dead` isn't in the guide's syntax.

    Don't remove or change any paths. Use PowerPath's display commands and the switch and array tools to find the cause. Then contact the storage team and Dell support, and use Dell's guide for your version. The safety advice is general guidance, not a Dell procedure. Other versions weren't checked.


---

## Common Check Sequences

Runbooks for the most common PowerPath tasks. Use these as a checklist during troubleshooting or after SAN maintenance.

### Quick Health Check


!!! danger "Commands that can remove paths were taken out"
    Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt check` **offers to remove dead paths**, so it isn't a read-only check. Where apps can use native paths, it can cause **data loss or make data unavailable**. The guide also says not to use its `force` option in production. `powermt remove` removes paths, and removing a device's last path interrupts access to its data. `powermt remove dead` isn't in the guide's syntax.

    Don't remove or change any paths. Use PowerPath's display commands and the switch and array tools to find the cause. Then contact the storage team and Dell support, and use Dell's guide for your version. The safety advice is general guidance, not a Dell procedure. Other versions weren't checked.

### Path Count Per Device

```bash
# Summary per device (alive vs dead)
powermt display dev=all | awk '
    /emcpower/ { dev=$1; alive=0; dead=0 }
    /alive/    { alive++ }
    /dead/     { dead++ }
    /^$/       { if (dev) printf "%s  alive: %d  dead: %d\n", dev, alive, dead; dev="" }
'
```

### Service and Driver Status (Linux)

```bash
# PowerPath daemon status
systemctl status PowerPath
service PowerPath status

# Check loaded driver
lsmod | grep emcpower

# Kernel module version
modinfo emcpower | grep version
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `modinfo: ERROR: Module emcpower not found in directory /lib/modules/5.15.0-84-generic/kernel` | **Stop. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, to clear this error.** Hosts could lose access to their storage. Keep the logs, check the paths without changing anything, and contact Dell support. |

### Post-Maintenance Validation

After any SAN maintenance (zoning changes, LUN remapping, path reconfiguration):

```bash
# 1. Rescan for new devices
powermt config

# 2. Verify all paths recovered
powermt display dead

# 3. Confirm path balance
powermt display dev=all | grep -E "emcpower|alive|dead"

# 4. Save new configuration
powermt save
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Powerpath — Procedures](../procedures/)
- [Powerpath — Scripts](../scripts/)
- [Powerpath — Health Checks](../health-checks/)
