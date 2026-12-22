---
tags:
  - operations
  - san
---
# Cisco MDS 9000 — Common Operational Issues

*Applies to: Cisco MDS / NX-OS*
![Cisco MDS 9000 — Common Operational Issues](../../../../assets/san-cisco-mds-operations-common-issues.svg)

```bash
# Identify the port and check detailed status
show interface fc1/3

# Check SFP / transceiver health
show interface fc1/3 transceiver

# Look for port error reason
show interface fc1/3 | include reason

# Check recent log events for this interface
show logging last 100 | grep fc1/3
```

```bash
# Find the reason for errDisabled
show interface fc1/4 | include err

# Check recent log for the error event
show logging last 100 | grep fc1/4
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `% Ambiguous command: "show interface fc1/4 | include err"` | Use pipe syntax correctly with `show interface fc1/4 | include "err-disabled"` or remove the pipe and use `show interface fc1/4` to view full details. |

!!! danger "Don't turn a port off and on just to clear an error"
    If the port is a link between switches, or a host's only working path, this can cut off storage. Find out what uses the port, why it was disabled, and whether every affected host has another working path. Then get your SAN team's approval, and use Cisco's steps for your exact switch model and NX-OS version. This is a general safety rule, not a Cisco procedure.

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

```bash
# Step 1 — Is the host HBA logged into the fabric?
show flogi database vsan 10 | grep <host-pwwn>
# If missing: the HBA hasn't logged in — check port state and VSAN assignment

# Step 2 — Is the storage target logged in?
show flogi database vsan 10 | grep <storage-pwwn>

# Step 3 — Is there a zone containing both?
show zone member pwwn <host-pwwn> vsan 10
# Output should show the zone name and the storage port alias

# Step 4 — Is the zone set active?
show zoneset active vsan 10 | grep <zone-name>

# Step 5 — Are both devices in the same VSAN?
show vsan membership interface fc<x/y>   # for host port
show vsan membership interface fc<x/z>   # for storage port
```

```text
# These commands only show information
show zone status vsan 10
show zone pending-diff vsan 10
show zoneset active vsan 10
```

Find out who made each pending change. **`zone commit` applies all of them.** After checking the zoneset name, use this order in enhanced mode: activate, run `show zone pending-diff` again, then commit. See Cisco's [zoning guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/fabric/cisco-mds-9000-nx-os-fabric-configuration-guide-9x/configuring_and_managing_zones.html).

```bash
# Verify current alias-to-WWPN mapping
show device-alias database | grep <alias-name>

# Verify active zone members (resolved WWPNs)
show zoneset active vsan 10

# If stale: deactivate, re-commit alias DB, reactivate
device-alias commit
zoneset activate name <zoneset-name> vsan 10
```

```bash
# List all zones in VSAN
show zone vsan 10

# Find zones containing a specific WWPN no longer in FLOGI
show zone member pwwn <old-pwwn> vsan 10

# Remove the member from the zone
zone name <zone-name> vsan 10
  no member device-alias <old-alias>

# Check the active zoneset name, then activate it
show zoneset active vsan 10
zoneset activate name <zoneset-name> vsan 10

# Enhanced mode only: check every pending change, then commit
show zone pending-diff vsan 10
zone commit vsan 10
copy running-config startup-config
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: Zoneset <zoneset-name> is currently active and cannot be modified` | Don't deactivate the active zoneset: it can stop storage traffic, including IVR traffic in other VSANs. Check `show zoneset active` and `show zone pending-diff`, then edit the full zoneset and activate it again. |

```bash
# Check ISL port detail
show interface fc2/1

# Check trunk state
show trunk

# Check port-channel (if ISLs are bundled)
show port-channel summary
show interface san-port-channel 1

# Check topology
show topology
show fcdomain domain-list vsan 10
```

```bash
# Confirm rapid flap events in log
show logging last 100 | grep fc1/6

# Check error counters
show interface fc1/6 counters errors

# Check SFP optical power
show interface fc1/6 transceiver
```

```bash
interface fc1/6
  shutdown
```

```bash
# Check overall CPU
show system resources

# Identify the top consuming process
show processes cpu sort | head -20

# Check if port flap storm is the cause (high FC-related process CPU)
show logging last 200 | grep -i "link down\|flogi"
```

```bash
show fcdomain vsan 10
show fcdomain domain-list vsan 10
```

!!! danger "Restarting a domain can stop traffic"
    - `fcdomain restart disruptive` stops data traffic on **every switch in the VSAN**.
      Most changes need it, including manually set domain IDs.
    - A **nondisruptive** restart still stops traffic **on that switch**. Cisco only allows
      it when you change a preferred ID to a static one, and the ID stays the same.
    - Before either one, get change approval and check that hosts have working paths through the
      other fabric. Contact Cisco support if you're not sure. See Cisco's [domain guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/system-management/cisco-mds-9000-nx-os-system-management-configuration-guide-9x/configuring_domain_parameters.html).

Set the new switch's domain ID **before you connect it**, while it has no hosts or storage. Choose an ID that isn't used in the fabric, and follow Cisco's steps. Check that the running ID matches (`show fcdomain domain-list vsan 10`) before you turn on the ISL.

```bash
# Review install status
show install all status

# Review install log
show install all failure-reason
```

Don't just run the install again. Find out why it failed first, then follow the upgrade steps in [Install and Upgrade](../install-upgrade/). Contact Cisco support if a module or supervisor isn't healthy.

```bash
# Always save after any change
copy running-config startup-config

# Or use the checkpoint mechanism before changes
checkpoint pre-change
```

```bash
show startup-config | head -20
# Confirm timestamp matches the last intended save
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Cisco MDS 9000 — Backup and Restore](backup-restore.md)
- [Cisco MDS 9000 — CLI Reference](cli-reference.md)
- [Cisco MDS 9000 — Health Checks](health-checks.md)
- [MDS — Operations](index.md)
- [Cisco MDS — Architecture](../../architecture/)
- [Cisco MDS — Initial Deployment](../../deploy/)
- [MDS — Security](../../security/)
- [MDS — Troubleshooting](../../troubleshooting/)
