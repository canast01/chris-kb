---
tags:
  - dell
description: "Host-based multipath I/O software — automatic path failover, dynamic load balancing, and LUN path management for Dell/EMC arrays across Linux, Windows..."
---
# Dell PowerPath

<div class="kb-summary">
Host-based multipath I/O software — automatic path failover, dynamic load balancing, and LUN path management for Dell/EMC arrays across Linux, Windows, AIX, HP-UX, and Solaris.

*Applies to: PowerPath*
</div>

!!! danger "Don't run `powermt restore` based on this page"
    This page still needs a full review. Dell's *PowerPath 8.x CLI and System Messages Reference* says that `powermt restore` **tests paths and can change them**. If a working path fails its test, the command **marks it dead**. Other paths on the same HBA and port may be marked dead too. It also tries to bring back dead storage devices. Some may be dead because of write errors that could damage data, and more writes could make that worse. On Unity, VNX and CLARiiON, it also moves LUNs to their default storage processor. It **doesn't reload saved settings**: the guide lists `powermt load` for that.

    **Don't run `restore`, `load`, `config` or `save` from this page, or run `restore` automatically at startup.** Find the cause first, and check every path and device without changing anything. Then contact the storage team and Dell support, and use Dell's guide for your version. Other versions weren't checked.

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="architecture/">
  <strong>Architecture</strong>
  <span>How it works, integrations, and design standards.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>CLI reference, health checks, procedures, lifecycle, backup, and scripts.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Authentication, access control, encryption, and hardening.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Common issues, diagnostics, and escalation.</span>
</a>

</div>

## Overview

Dell PowerPath is host-based multipath I/O software that manages multiple physical paths between a host and storage arrays from Dell/EMC, providing automatic path failover and dynamic load balancing. It runs on Linux, Windows, AIX, HP-UX, and Solaris, and is controlled via the `powermt` CLI. PowerPath presents a single pseudo device per LUN to the OS, abstracting the underlying physical paths.

## Where It Fits

| Use Case |
|---|
| Hosts connected to Dell/EMC arrays (PowerMax, VMAX, Unity, PowerStore) over Fibre Channel or iSCSI |
| Production environments requiring automatic path failover without host-side intervention |
| Performance-sensitive workloads that benefit from intelligent load balancing across multiple HBA paths |
| Environments with zoning changes or fabric maintenance where path counts change dynamically |
| Any host where native OS multipath (DM-Multipath) is being replaced or supplemented with a vendor-managed solution |

## Daily Checks

| Check | Command | Notes |
|---|---|---|
| Run `powermt display dev=all` and scan for paths in `dead` or `unlic` | `powermt display dev=all` |  |
| Verify all pseudo devices show the expected number of active paths |  |  |
| Check that each array class has its default load balancing policy (not RoundRobin or |  |  |
| Confirm `powermt check_registration` shows a valid, non-expired licens | `powermt check_registration` |  |
| Review OS system logs (`/var/log/messages` on Linux) for HBA or path e | `/var/log/messages` |  |
| After any fabric or zoning change, recount paths per device and compar |  |  |
| Verify `powermt display ports class=all` shows all HBA ports in an `al | `powermt display ports class=all` |  |

## Health Commands

```bash
# Display all PowerPath managed devices and their path states
powermt display dev=all

# Display all HBA port states
powermt display ports class=all

# Show current load balancing policy and PowerPath options
powermt display options

# Check PowerPath license registration status
powermt check_registration

# Show installed PowerPath version
powermt version

# Test and restore all paths (marks dead paths for retry)
powermt restore
```


```text title="Expected output"
Symmetrix ID: 000123456789ABCD
Logical device name: emcpowerb
Symmetrix address: 50:00:14:40:12:34:56:78
Director: 4e
Port: 0
Physical device name: sdb
Capacity: 2097152 blocks
Megabytes: 1048576
Number of Paths: 4
Failed paths: 0
Standby paths: 0
Dead paths: 0

HBA Port WWN: 50:00:09:73:12:34:56:78 Class: FA Port: 0 Status: OPEN
HBA Port WWN: 50:00:09:73:12:34:56:79 Class: FA Port: 1 Status: OPEN
HBA Port WWN: 50:00:09:73:12:34:56:7a Class: FA Port: 2 Status: OPEN
HBA Port WWN: 50:00:09:73:12:34:56:7b Class: FA Port: 3 Status: OPEN

Load Balancing Policy: Adaptive
Failover Mode: Enabled
Restore Options: Enabled
Auto-failback: Disabled

PowerPath License Status: REGISTERED
License Expiration: 2025-12-31
Licensed Capacity: 10TB

PowerPath Version: 6.2.1.0
Build: 2023.11.15

All paths restored. 0 paths marked for retry.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `powermt: Command not found` | Install PowerPath package with `rpm -ivh PowerPath*.rpm` or verify `/opt/emc/powerpath/bin` is in your PATH. |
    | `powermt: Not authorized to run this command` | Run commands with `sudo` or add your user to the `powerpath` group with `usermod -a -G powerpath <username>`. |
    | `No Symmetrix devices found` | Verify storage array is zoned and LUNs are presented to the host using `powermt config` to rescan for devices. |
## Common Issues

| Symptom | Likely Cause | Action |
|---|---|---|
| Path shown as `dead` in `powermt display dev=all` | FC cable/SFP failure, switch port error, or zoning misconfiguration | Check fabric switch logs and HBA port state; run `powermt restore` after fix |
| Devices showing as `pseudo` with no paths | LUN not presented to host, or `powermt config` not run after new LUN mapping | Verify LUN masking at array; run `powermt config` to discover new devices |
| Policy shown as `BasicFailover` | License expired or not properly applied | Run `powermt check_registration`; reapply license and run `powermt config` |
| Path state `unlic` | License missing or configured after LUN was already under PowerPath management | Confirm license with `powermt check_registration`; rerun `powermt config` |
| Path thrashing (intermittent dead/alive cycling) | Flapping SFP, marginal FC cable, or oversubscribed switch port | Inspect physical layer; check switch error counters; replace suspect hardware |
| Configuration lost after reboot | `powermt save` was not run after last policy or path change | Always run `powermt save` after any configuration change to persist settings |

## Operational Tasks

| Task | Command |
|---|---|
| After any LUN is added or removed, run `powermt config` followed by `powermt dis |  |
| Change load balancing policy per array class, for example `powermt set policy=co class=unity` and per | `powermt save` |
| After fabric maintenance or zoning changes, run `powermt restore` to bring dead |  |
| Verify path counts per device against site baseline documentation after any SAN |  |
| Check registration and license validity with `powermt check_registration` after |  |
| Use `powermt display dev=<device>` to investigate a specific pseudo device in de |  |
| Retire a device | Don't remove any paths. Find out what still uses the device, then get help from the storage team and Dell support. |

## Upgrade Notes

| Step | Action |
|---|---|
| 1 | Record the current state before upgrade: run `powermt display dev=all` and `powermt display options` and save the output |
| 2 | Confirm OS and kernel version compatibility against the Dell PowerPath support matrix for the target version |
| 3 | Run `powermt save` to persist current configuration so it can be restored if the upgrade needs to be rolled back |
| 4 | Stop applications or quiesce I/O if the upgrade requires unloading the PowerPath kernel module (check release notes) |
| 5 | Install the new PowerPath package using the OS package manager (e.g., `rpm -Uvh` on RHEL/SLES) |
| 6 | After installation, run `powermt check_registration` to confirm the license is recognised under the new version |
| 7 | Run `powermt display dev=all` and compare path counts and policy against the pre-upgrade baseline; run `powermt restore` if any paths are in `dead` state |

## Best Practices

| Recommendation | Detail |
|---|---|
| Use the CLAROpt (`co`) policy for Unity, VNX and CLARiiON, its default; PowerMax and PowerStore default to ad | do not use RoundRobin, which ignores array-side optimisation |
| Run `powermt save` immediately after every policy change, | Run `powermt save` immediately after every policy change, path addition, or `powermt config` operation to ensure settings persist across reboots |
| Maintain a documented baseline of expected path counts per host and device | compare after every fabric or zoning change |
| Run `powermt check_registration` after any OS upgrade or | Run `powermt check_registration` after any OS upgrade or kernel update to confirm the license is still valid |
| After any fabric change, run `powermt restore` before checking path state | this instructs PowerPath to retry paths marked dead |
| Do not mix PowerPath and DM-Multipath managing the same devices on the same host | disable DM-Multipath for devices managed by PowerPath |
| Review the Dell PowerPath release notes and support matrix | Review the Dell PowerPath release notes and support matrix before any kernel or OS upgrade to confirm compatibility |
