---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "PowerPath diagnostic commands: check path state and count with powermt display dev=all to identify dead or alive paths, verify license with powermt..."
---
# PowerPath — Diagnostics

<div class="kb-summary">
PowerPath diagnostic commands: check path state and count with <code>powermt display dev=all</code> to identify dead or alive paths, verify license with <code>powermt check_registration</code>, inspect the PowerPath kernel module and HBA port state on Linux, correlate with FC switch fabric events (Brocade <code>errshow</code>, Cisco <code>show fcns database</code>), confirm array front-end port state at the array console, and collect a support bundle for Dell escalation.

*Applies to: PowerPath*
</div>

!!! danger "Don't run `powermt restore` based on this page"
    This page still needs a full review. Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt restore` **tests paths and can change them**. If a working path fails its test, the command **marks it dead**. Other paths on the same HBA and port may be marked dead too. It also tries to bring back dead storage devices. Some may be dead because of write errors that could damage data, and more writes could make that worse. On Unity, VNX and CLARiiON, it also moves LUNs to their default storage processor. It **doesn't reload saved settings**: the guide lists `powermt load` for that.

    **Don't run `restore`, `load`, `config` or `save` from this page, or run `restore` automatically at startup.** Find the cause first, and check every path and device without changing anything. Then contact the storage team and Dell support, and use Dell's guide for your version. Other versions weren't checked.

![PowerPath — Diagnostics](../../../../../assets/storage-dell-powerpath-troubleshooting-diagnostics.svg)

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_initial_diagnostic_commands: "Step 1 — Initial diagnostic commands" {shape: rectangle}
step_2_linuxspecific_diagnostics: "Step 2 — Linux-specific diagnostics" {shape: rectangle}
step_3_windowsspecific_diagnostics: "Step 3 — Windows-specific diagnostics" {shape: rectangle}
step_4_san_fabric_diagnostics: "Step 4 — SAN fabric diagnostics" {shape: rectangle}
step_5_arrayside_diagnostics: "Step 5 — Array-side diagnostics" {shape: rectangle}
step_6_support_bundle_collection: "Step 6 — Support bundle collection" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_initial_diagnostic_commands: investigate
symptom -> step_2_linuxspecific_diagnostics: investigate
symptom -> step_3_windowsspecific_diagnostics: investigate
symptom -> step_4_san_fabric_diagnostics: investigate
symptom -> step_5_arrayside_diagnostics: investigate
symptom -> step_6_support_bundle_collection: investigate
step_1_initial_diagnostic_commands -> resolution
step_2_linuxspecific_diagnostics -> resolution
step_3_windowsspecific_diagnostics -> resolution
step_4_san_fabric_diagnostics -> resolution
step_5_arrayside_diagnostics -> resolution
step_6_support_bundle_collection -> resolution
```

## Before you begin

- **Access:** Root on the affected Linux host, or Administrator on Windows; SSH or console access to FC switches for fabric-level diagnostics; storage array admin account (Unisphere, Unisphere for PowerMax) for array-side checks
- **Gather first:** the exact PowerPath output (`powermt display dev=all`), the affected LUN pseudo device names, the number of dead vs alive paths, and whether the issue is on one host or multiple hosts
- **Scope:** determine which layer has failed — PowerPath layer (module issue, license expired), HBA/OS layer (port offline, driver crash), fabric layer (FC zone, switch port), or array layer (FA port offline, LUN masking) — `powermt display dev=all` tells you what PowerPath sees, not what caused it

---

## Step 1 — Initial diagnostic commands

Run these first on any host reporting I/O issues or path loss:

```bash
# 1. Full device and path state
powermt display dev=all

# 2. HBA port states (all device classes)
powermt display ports class=all

# 3. Current policy and PowerPath options
powermt display options

# 4. License state
powermt check_registration

# 5. PowerPath version
powermt version

# 6. Check every device and path by hand. Don't count lines: a failed check also counts as zero
powermt display dev=all
```


```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Save the output of all commands before making any changes:

```bash
HOSTNAME=$(hostname -s)
TS=$(date +%Y%m%d_%H%M%S)
DIAG="${HOSTNAME}_powerpath_diag_${TS}.txt"

{
  echo "=== PowerPath Diagnostic: ${HOSTNAME} — $(date) ==="
  echo "--- powermt version ---"
  powermt version
  echo "--- powermt check_registration ---"
  powermt check_registration
  echo "--- powermt display options ---"
  powermt display options
  echo "--- powermt display dev=all ---"
  powermt display dev=all
  echo "--- powermt display ports class=all ---"
  powermt display ports class=all
} > "$DIAG"

echo "Diagnostic saved to: $DIAG"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `powermt: error: unable to connect to the PowerPath daemon` | **Stop. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, to clear this error.** Hosts could lose access to their storage. Keep the logs, check the paths without changing anything, and contact Dell support. |

---

## Step 2 — Linux-specific diagnostics

### Kernel module

```bash
# Confirm the PowerPath kernel module is loaded
lsmod | grep emcp

# Check the loaded module's version
modinfo emcp | grep -E "filename|version|description"

# Compare with the expected kernel version
uname -r

# Check for module load errors at boot time
dmesg | grep -i "emcp\|emcpower\|PowerPath" | head -50

# Check if the module is available for the current kernel
find /lib/modules/$(uname -r) -name "emcp*" 2>/dev/null
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `modinfo: ERROR: Module alias emcp not found.` | **Stop. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, to clear this error.** Hosts could lose access to their storage. Keep the logs, check the paths without changing anything, and contact Dell support. |

### PowerPath service

```bash
# Check the PowerPath daemon status
systemctl status PowerPath

# View recent service log entries
journalctl -u PowerPath --since "2 hours ago" --no-pager

# Check the service start time (to correlate with path events)
systemctl show PowerPath --property=ActiveEnterTimestamp
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Failed to get properties: Unit PowerPath.service is not loaded.` | **Stop. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, to clear this error.** Hosts could lose access to their storage. Keep the logs, check the paths without changing anything, and contact Dell support. |

### HBA port state

```bash
# List all FC HBA ports and their state
ls /sys/class/fc_host/
for host in /sys/class/fc_host/host*; do
    port=$(basename $host)
    state=$(cat ${host}/port_state 2>/dev/null)
    wwpn=$(cat ${host}/port_name 2>/dev/null)
    speed=$(cat ${host}/speed 2>/dev/null)
    echo "${port}: state=${state} wwpn=${wwpn} speed=${speed}"
done

# Detailed HBA info via systool (if sysfsutils is installed)
systool -c fc_host -v

# HBA error statistics
for host in /sys/class/fc_host/host*; do
    port=$(basename $host)
    echo "=== ${port} statistics ==="
    cat ${host}/statistics/link_failure_count 2>/dev/null && echo " (link_failure_count)"
    cat ${host}/statistics/loss_of_signal_count 2>/dev/null && echo " (loss_of_signal_count)"
    cat ${host}/statistics/error_frames 2>/dev/null && echo " (error_frames)"
    cat ${host}/statistics/invalid_crc_count 2>/dev/null && echo " (invalid_crc_count)"
done
```

### Kernel messages

```bash
# SCSI and multipath-related kernel messages
dmesg | grep -iE "scsi|multipath|emcpower|powerpath|hba|fibre|fc_host" | tail -100

# Real-time kernel messages (watch during path restore)
dmesg -w | grep -iE "scsi|emcpower|powerpath"

# System log (path state change events)
grep -iE "emcp|PowerPath|dead path|path restored|SCSI error" /var/log/messages | tail -100

# journald equivalent
journalctl -k --since "2 hours ago" --no-pager | grep -iE "emcp|powerpath|scsi"
```

### SCSI device layer

```bash
# List all SCSI block devices (raw paths before PowerPath abstraction)
lsblk -S

# Confirm pseudo devices exist and are accessible
ls -la /dev/emcpower* 2>/dev/null
# Each emcpower* device corresponds to one LUN

# Check block device I/O queue state
cat /sys/block/sda/device/state 2>/dev/null
# 'running' is normal; 'offline' indicates a SCSI transport failure
```

### iSCSI-specific (if using iSCSI)

```bash
# Show iSCSI sessions
iscsiadm -m session

# Show detailed iSCSI session info
iscsiadm -m session -P 3

# Check iSCSI initiator IQN
cat /etc/iscsi/initiatorname.iscsi
```

---

## Step 3 — Windows-specific diagnostics

```powershell
# PowerPath device status
powermt display dev=all

# PowerPath service status
Get-Service -Name "EMCPower*"
Get-Service -Name "PowerPath*"

# Check if PowerPath driver is loaded
Get-WmiObject Win32_SystemDriver | Where-Object { $_.Name -match "emcpower" } |
    Select-Object Name, State, Status

# View recent PowerPath events in Windows Event Log
Get-WinEvent -LogName "System" -MaxEvents 100 |
    Where-Object { $_.ProviderName -match "emcpower|PowerPath" }

Get-WinEvent -LogName "Application" -MaxEvents 100 |
    Where-Object { $_.ProviderName -match "emcpower|PowerPath" }

# Disk status (confirm PowerPath disks are online)
Get-Disk | Select-Object Number, FriendlyName, OperationalStatus, HealthStatus

# HBA port info via WMI
Get-WmiObject -Namespace "root\WMI" -Class "MSFC_FCAdapterHBAAttributes" |
    Select-Object NodeWWN, PortWWN, NumberOfPorts
```

---

## Step 4 — SAN fabric diagnostics

When PowerPath dead paths do not recover after `powermt restore`, the issue is in the fabric or at the array. Run these on the switch, not on the host.

### Brocade (FOS)

```bash
# Port state for the switch port connected to the HBA
portshow <port_number>

# Fabric name server — confirm host initiator is logged in
nsshow
nsallshow

# Check port error counters
porterrshow

# Recent fabric event log
errshow

# Zone configuration — confirm this initiator and target are in the same zone
zoneshow
cfgshow
```

### Cisco MDS

```bash
# Port state for the switch port connected to the HBA
show interface fc1/4

# Name server — confirm host initiator is logged in
show fcns database

# Port error counters
show interface fc1/4 counters

# Zone set configuration
show zoneset active vsan <vsan_id>
show zone name <zone_name> vsan <vsan_id>
```

---

## Step 5 — Array-side diagnostics

Check at the storage array console when fabric-layer diagnostics show the fabric is healthy but paths remain dead.

### Unity (Unisphere)

- **System** > **Connectivity** > **FC Ports** — confirm all front-end ports are online
- **System** > **Hosts** — confirm the host is registered with correct WWNs; check connectivity status
- **Storage** > **LUNs** — confirm the LUN is in Ready state and the health is OK
- **Storage** > **Host Access** — confirm the LUN is included in the correct access policy or host group

### PowerMax (Unisphere for PowerMax)

- **System** > **Director and Port** — confirm FA (Front-end Adapter) ports are online and showing initiator logins
- **Connectivity** > **Host Views** — confirm the masking view for this host includes the expected LUNs
- **Performance** > **Frontend** — check for I/O errors or port saturation on the FA ports

---

## Step 6 — Support bundle collection

```bash
#!/bin/bash
# powerpath_support_collect.sh — Collect PowerPath diagnostic data for Dell Support
# Run as root on the affected host

HOSTNAME=$(hostname -s)
TS=$(date +%Y%m%d_%H%M%S)
OUTDIR="/tmp/pp_support_${HOSTNAME}_${TS}"
mkdir -p "$OUTDIR"

collect() {
  local label="$1"; shift
  echo "Collecting: ${label}"
  "$@" > "${OUTDIR}/${label}.txt" 2>&1 || true
}

# PowerPath data
collect "powermt_version"              powermt version
collect "powermt_check_registration"   powermt check_registration
collect "powermt_display_dev_all"      powermt display dev=all
collect "powermt_display_ports"        powermt display ports class=all
collect "powermt_display_options"      powermt display options

# OS and kernel
collect "uname"                        uname -a
collect "os_release"                   cat /etc/os-release
collect "kernel_modules"               lsmod

# HBA info
collect "fc_host_info"                 systool -c fc_host -v
collect "dmesg_scsi"                   bash -c "dmesg | grep -iE 'scsi|emcpower|powerpath|hba' | tail -200"

# Syslog
collect "syslog_emcp"                  bash -c "grep -iE 'emcp|powerpath|scsi error' /var/log/messages | tail -200"

# PowerPath service
collect "powerpath_service"            systemctl status PowerPath
collect "powerpath_journal"            bash -c "journalctl -u PowerPath --since '24 hours ago' --no-pager"

# Archive
tar -czf "/tmp/pp_support_${HOSTNAME}_${TS}.tar.gz" -C /tmp "pp_support_${HOSTNAME}_${TS}"
echo ""
echo "Support bundle: /tmp/pp_support_${HOSTNAME}_${TS}.tar.gz"
echo "Attach this file to your Dell support case."
```

---

## Log locations

| Platform | Log Location | What to Look For |
|---|---|---|
| Linux | `/var/log/messages` | `emcp`, `PowerPath`, `dead path`, `path restored`, `SCSI error` |
| Linux (systemd) | `journalctl -k` | Kernel messages with `emcp` or `scsi` keywords |
| Linux kernel ring | `dmesg` | Real-time SCSI transport and HBA events |
| Windows | Event Log — System + Application | Source: `emcpower`, `PowerPath` |
| AIX | `/var/adm/ras/errlog` (`errpt`) | PowerPath and SCSI-related error entries |
| HP-UX | `/var/adm/syslog/syslog.log` | PowerPath path state events |
| Brocade switch | `errshow` on the switch | Fabric events, port login/logout, CRC errors |
| Cisco MDS | `show logging` on the switch | Port state changes, FLOGI events |

---

## See also

- [PowerPath — Common Issues](../common-issues/)
- [PowerPath — Escalation](../escalation/)
- [PowerPath — Health Checks](../../operations/health-checks/)

## Verify resolution

- `powermt display dev=all` shows no dead paths — all paths show `alive` for the affected LUNs
- Every expected device and path is listed and `alive`. A blank result or a count of zero **isn't** proof
- `powermt check_registration` shows the license is valid and not expired
- The host application can successfully read from and write to the affected LUN without I/O errors
- `dmesg | grep -i "emcpower\|SCSI error" | tail -10` shows no new error events after the fix was applied
