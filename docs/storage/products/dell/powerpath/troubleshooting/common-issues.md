---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Common Issues reference covering Dead Path Triage Flow, Dead Paths, All Paths Dead to a Device, Device Not Visible After LUN Provisioning, Incorrect Path..."
---
# PowerPath — Common Issues

<div class="kb-summary">
Common Issues reference covering Dead Path Triage Flow, Dead Paths, All Paths Dead to a Device, Device Not Visible After LUN Provisioning, Incorrect Path Count and 6 more sections.

*Applies to: PowerPath*
</div>

!!! danger "Don't run `powermt restore` based on this page"
    This page still needs a full review. Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt restore` **tests paths and can change them**. If a working path fails its test, the command **marks it dead**. Other paths on the same HBA and port may be marked dead too. It also tries to bring back dead storage devices. Some may be dead because of write errors that could damage data, and more writes could make that worse. On Unity, VNX and CLARiiON, it also moves LUNs to their default storage processor. It **doesn't reload saved settings**: the guide lists `powermt load` for that.

    **Don't run `restore`, `load`, `config` or `save` from this page, or run `restore` automatically at startup.** Find the cause first, and check every path and device without changing anything. Then contact the storage team and Dell support, and use Dell's guide for your version. Other versions weren't checked.

![PowerPath — Common Issues](../../../../../assets/storage-dell-powerpath-troubleshooting-common-issues.svg)

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
dead_path_triage_flow: "Dead Path Triage Flow" {shape: rectangle}
dead_paths: "Dead Paths" {shape: rectangle}
all_paths_dead_to_a_device: "All Paths Dead to a Device" {shape: rectangle}
device_not_visible_after_lun_provisi: "Device Not Visible After LUN Provisioning" {shape: rectangle}
incorrect_path_count: "Incorrect Path Count" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> dead_path_triage_flow: investigate
symptom -> dead_paths: investigate
symptom -> all_paths_dead_to_a_device: investigate
symptom -> device_not_visible_after_lun_provisi: investigate
symptom -> incorrect_path_count: investigate
diagnostic_flow -> resolution
dead_path_triage_flow -> resolution
dead_paths -> resolution
all_paths_dead_to_a_device -> resolution
device_not_visible_after_lun_provisi -> resolution
incorrect_path_count -> resolution
```

## Diagnostic Flow

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

## Dead Path Triage Flow

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

## Dead Paths

**Symptom:** `powermt display dev=all` shows one or more paths in `dead` state for a pseudo device.

**Impact:** Reduced path redundancy. I/O continues on surviving `alive` paths, but failover capacity is reduced. If all paths to a device go dead, I/O to that device will fail.

```bash
# Identify dead paths
powermt display dev=all | grep -B 2 dead

# Attempt automatic path restore (forces PowerPath to retry all dead paths immediately)
powermt restore

# Check every device and path by hand. Don't count lines: a failed check also counts as zero
powermt display dev=all
```


```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

If paths remain dead after `powermt restore`:

1. Check HBA port state on the host:

    ```bash
    # Linux — check FC HBA port state
    systool -c fc_host -v | grep -E "port_name|port_state|speed"

    # Confirm expected HBA ports are online
    cat /sys/class/fc_host/host*/port_state
    ```

2. Check SAN switch port state (Brocade and Cisco examples):

    ```bash
    # Brocade — check the switch port connected to the HBA
    portshow <port_number>
    # Look for: No_Light, No_Sync, or Offline state

    # Cisco MDS
    show interface fc1/4
    # Look for: (notconnected), (err-disabled), or (down)
    ```

3. Check array port state on the storage array management console:
    - Confirm the array front-end port is online and the fabric login from the host initiator is visible
    - On Unity: **Access** > **FC Ports** — confirm the port shows "Online"
    - On PowerMax Unisphere: **Connectivity** > **Ports** — confirm port status

---

## All Paths Dead to a Device

**Symptom:** A pseudo device shows zero `alive` paths. I/O to the device has failed. Applications on this host have lost access to the storage.

**Immediate actions:**

!!! danger "Don't reset adapters to find storage or fix lost paths"
    Red Hat says an LIP (`issue_lip`) is **essentially a bus reset that adds and removes
    devices**. If you reset every adapter, **the host could lose all its storage**. The
    command can also finish **before the scan does**. It can be needed for a **new** Fibre
    Channel target. Only use it with the vendor's steps and approval. See [Red Hat's RHEL 7
    guide](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/7/html/storage_administration_guide/scanning-storage-interconnects), and the guide for your version.

1. **The apps have already lost this storage.** Tell the incident lead, app owners, and SAN
   and storage teams. Contact Dell Support.
2. Find out if other disks or hosts are affected. **Those disks may still work through the
   same adapters**, so a reset could make things worse.
3. Save the host, PowerPath, switch and array logs. Find out what changed and when.
4. Match the disk's WWN. Don't format, repair or write to it, and don't move it to another
   host. **The data may still be there.**
5. With the SAN and storage teams, check the causes below **without changing them**.
6. Follow Dell's steps for your exact version, with approval. Before you restart an app,
   have its owner check the data.

Check these causes in order:
- **Array-side**: LUN masking removed, or storage view/masking view deleted accidentally
- **Fabric-side**: Zoning change removed this initiator from the zone set; switch port offline
- **Host-side**: Both HBA ports offline (driver crash, hardware failure, or power issue)

---

## Device Not Visible After LUN Provisioning

**Symptom:** A new LUN has been provisioned at the array and masked to this host, but it does not appear in `powermt display dev=all`.

```bash
# 1. Rescan the SCSI bus at the HBA level to make the OS see the new LUN
# Repeat for each HBA host adapter
echo "- - -" > /sys/class/scsi_host/host0/scan
echo "- - -" > /sys/class/scsi_host/host1/scan

# On RHEL/OEL — use the rescan utility if installed
/usr/bin/rescan-scsi-bus.sh -a

# 2. Run powermt config to discover newly visible devices
powermt config

# 3. Confirm the new pseudo device appears
powermt display dev=all

# 4. Verify path count on the new device
powermt display dev=<new-pseudo-device>

# 5. Set policy and persist
powermt set policy=co class=unity
powermt save
```


```text title="Expected output"
(The output depends on your PowerPath version and arrays. See Dell's PowerPath CLI reference for your version.)
```

If the device still does not appear after HBA rescan and `powermt config`:
- Confirm at the array that the LUN is in a ready/online state (not provisioning or in error)
- Confirm the host HBA WWN or iSCSI IQN is registered in the correct host group
- Confirm the new LUN is included in the masking view — adding a LUN to the array but forgetting to include it in the masking view is a common error

---

## Incorrect Path Count

**Symptom:** `powermt display dev=all` shows fewer paths per device than the expected design baseline (e.g., seeing 2 paths when 4 are expected).

**Expected path count by design:**

| Fabric Design | Expected Paths per LUN |
|---|---|
| Single fabric, single HBA port | 1 (no redundancy — avoid) |
| Dual fabric, one HBA port per fabric | 2 |
| Dual fabric, two HBA ports per fabric | 4 |
| Dual fabric, two HBA ports × two array ports per fabric | 8 |

```bash
# Check path count per device
powermt display dev=all

# Compare against baseline
cat <hostname>-powermt-baseline-<date>.txt

# Identify which specific path is missing
powermt display dev=<device>
# Note the HBA port and target port for each path — identify which is absent
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Symmetrix ID not found or device offline` | Check the device name, the array and the host's paths without changing anything. If you aren't sure, contact Dell support. |

**Causes of low path count:**

- One SAN fabric is unavailable (switch power failure, ISL failure)
- One HBA port is offline (cable disconnected, SFP failure, HBA hardware failure)
- Array FA port offline (array maintenance, port failure)
- Zoning change removed one initiator-target pair from the active zone set
- PowerPath ran `powermt config` before all HBA ports had logged into the fabric after a reboot

**Resolution:** Identify which path is missing using the device detail output. Trace the missing path from HBA port through the fabric to the array port. Check the SAN switch for the missing path's port state and zone membership.

---

## Wrong Load Balance Policy

**Symptom:** `powermt display options` or per-device `powermt display dev=all | grep policy` shows `BasicFailover` or a policy other than the class default on Dell/EMC arrays.

```bash
# Check current global policy
powermt display options

# Check per-device policy
powermt display dev=all | grep -i policy

# Set Unity devices back to their default (co); PowerMax and PowerStore default to ad, Symmetrix to so
powermt set policy=co class=unity

# For specific storage class only
powermt set policy=co class=clariion
powermt set policy=so class=symm

# Confirm the change applied
powermt display options

# Persist — do not skip this step
powermt save
```


```text title="Expected output"
(The output depends on your PowerPath version and arrays. See Dell's PowerPath CLI reference for your version.)
```

**Why policy matters:** `RoundRobin` sends I/O over non-optimised (standby storage processor) paths on active/passive arrays like Unity and older CLARiiON. The array must trespass those I/Os to the owning SP, adding latency. CLAROpt is ALUA-aware and only uses optimised paths under normal conditions.

---

## PowerPath Not Starting After Reboot

**Symptom:** After host reboot, `powermt display dev=all` returns an error ("cannot connect to PowerPath daemon" or "powermt: command not found errors"). The `/dev/emcpower*` devices are missing.


!!! danger "Commands to start PowerPath, restart it or load its driver removed"
    They could interrupt access to storage. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, from this page. **If the host can't reach some of its storage, don't restart the host either.** Keep the logs, check the host, switch and array without changing anything, and contact the storage team and Dell support. This is a general safety rule, not a Dell procedure.

**After resolving the module issue:**


!!! danger "Commands to start PowerPath, restart it or load its driver removed"
    They could interrupt access to storage. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, from this page. **If the host can't reach some of its storage, don't restart the host either.** Keep the logs, check the host, switch and array without changing anything, and contact the storage team and Dell support. This is a general safety rule, not a Dell procedure.

---

## Configuration Not Persisting Across Reboots

**Symptom:** After a reboot, `powermt display options` shows a different policy from the one you saved, or previously discovered devices need `powermt config` to be run again.

**Cause:** `powermt save` was not run after the last configuration change, so `powermt.custom` is stale or missing.

```bash
# Check if powermt.custom exists
ls -lh /etc/powermt.custom

# Check the last-modified date — if it predates the last change, save was missed
stat /etc/powermt.custom

# Set policy and save immediately
powermt set policy=co class=unity
powermt save

# Confirm by viewing the options
powermt display options
```


```text title="Expected output"
(The output depends on your PowerPath version and arrays. See Dell's PowerPath CLI reference for your version.)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `powermt: command not found` | **Stop. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, to clear this error.** Hosts could lose access to their storage. Keep the logs, check the paths without changing anything, and contact Dell support. |
    | `Invalid policy` or no change | Use a policy code, not its name: ad, co, lb, li, re, rr, so or si. co works only for Unity, VNX and CLARiiON. |

**Prevention:** After every approved change, check every device and path. Save the configuration only if everything is correct, using Dell's guide for your version.

---

## Path Flapping

**Symptom:** The host OS syslog shows repeated path dead and path restored messages for the same path. Application I/O shows intermittent latency spikes. The path state in `powermt display dev=all` alternates between `alive` and `dead`.

```bash
# Check for repeated path events in syslog
grep -i "emcp\|path dead\|path restored\|powerpath" /var/log/messages | tail -50

# Check HBA error statistics for the affected port
cat /sys/class/fc_host/host0/statistics/link_failure_count
cat /sys/class/fc_host/host0/statistics/loss_of_signal_count
cat /sys/class/fc_host/host0/statistics/error_frames

# Identify the affected path and its switch port from powermt output
powermt display dev=<device>
# Note the HBA port ID and target port for the flapping path

# Check the SAN switch for the affected port
# Brocade:
portshow <port>      # look for Link_Failures, Loss_of_Signal
errdump              # recent error log

# Cisco MDS:
show interface fc1/4  # look for link_failures, sync_loss
```

**Root cause and resolution:** Path flapping is a physical layer symptom. Common causes:
- Marginal SFP (transmit power below threshold intermittently)
- Damaged or contaminated FC cable or connector
- Oversubscribed switch port (BBCR/BBSCN issues)
- HBA SFP compatibility issue with the switch optic

Replace the suspect SFP or cable. After the physical fix, run `powermt restore` and monitor for 30–60 minutes.

---

## DM-Multipath Conflict on Linux

**Symptom:** Both `multipathd` and PowerPath are running on the same host. Duplicate devices appear (`/dev/emcpower*` and `/dev/mapper/*` for the same LUN). I/O errors or inconsistency may occur.

```bash
# Confirm multipathd is running
systemctl status multipathd

# Check if Dell/EMC devices are claimed by DM-Multipath
multipath -ll | grep -iE "DGC|EMC|SYMMETRIX"

# Add blacklist entries to /etc/multipath.conf
# (Edit the file and add the following inside the blacklist section)
# blacklist {
#     device {
#         vendor "DGC"
#         product ".*"
#     }
#     device {
#         vendor "EMC"
#         product "SYMMETRIX"
#     }
# }

# Reload multipathd to apply blacklist
systemctl reload multipathd

# Confirm Dell/EMC devices are no longer in multipath -ll
multipath -ll | grep -iE "DGC|EMC|SYMMETRIX"

# If multipathd is not needed on this host
systemctl disable --now multipathd
```

---

## Common Issues Reference

| Symptom | Likely Cause | Action |
|---|---|---|
| Dead paths after reboot | HBA login timing | `powermt restore`; check HBA port state |
| All paths dead to a device | Array masking or fabric failure | Verify LUN masking at array; check fabric zones |
| New LUN not visible | HBA not rescanned | Rescan SCSI bus; `powermt config` |
| `unlic` paths | License expired or not applied | `powermt check_registration`; re-register |
| Wrong policy (RoundRobin, BasicFailover) | Not set or not persisted | `powermt set policy=co class=unity`; `powermt save` |
| Fewer paths than expected | One fabric or HBA port offline | Check switch port state; check HBA port login |
| Path flapping | Marginal SFP, cable, or switch port | Check switch error counters; replace SFP or cable |
| DM-Multipath conflict | `multipathd` claiming same devices | Blacklist Dell/EMC devices in `multipath.conf` |
| PowerPath service not starting | Module not loaded; kernel update | **Stop. Don't start, stop, restart or reload PowerPath or `multipathd`, or load drivers, to clear this error.** Hosts could lose access to their storage. Keep the logs, check the paths without changing anything, and contact Dell support. |
| Configuration not persisting | `powermt save` not run | `powermt save` after every change |

---

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable

---

## See also

- [Powerpath — Diagnostics](../diagnostics/)
- [Powerpath — Escalation](../escalation/)
- [Powerpath — Health Checks](../../operations/health-checks/)
