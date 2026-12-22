---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
---
# Cisco MDS — Troubleshooting Diagnostics

*Applies to: Cisco MDS / NX-OS*
![Cisco MDS — Troubleshooting Diagnostics](../../../../assets/san-cisco-mds-troubleshooting-diagnostics.svg)


```bash
# Detailed single port status
show interface fc1/1

# All port error counters
show interface fc1/1 counters errors

# All port transmit/receive counters
show interface fc1/1 counters

# Clear counters to establish a fresh baseline
clear counters interface fc1/1

# Check immediately after clearing to confirm problem is active
show interface fc1/1 counters errors
```

```bash
# All line cards and supervisor modules — confirm all status is 'ok'
show module

# Detailed status for a specific module slot
show module 1

# Hardware diagnostic test results
show diagnostics result module 1

# Run hardware diagnostics (online, non-disruptive)
diagnostic start module 1 test all
show diagnostics result module 1
```

```bash
# View on-board flash log (persistent across reloads)
show logging onboard

# Filter to specific event type
show logging onboard stack-trace
show logging onboard error-stats
show logging onboard temperature-history
```

```bash
# Full environment summary (fans, power, temperature)
show environment

# Individual component checks
show environment fan
show environment power
show environment temperature

# Power budget
show environment power detail
```

```bash
# All registered devices per VSAN
show fcns database vsan 10

# Detailed (includes port type, device symbolic name)
show fcns database detail vsan 10

# Find a specific device by WWPN
show fcns database | grep <wwpn>

# Name server statistics
show fcns statistics vsan 10
```

```bash
# FSPF link state database
show fspf database vsan 10

# FSPF interface cost and state
show fspf interface fc2/1 vsan 10

# FSPF neighbors
show fspf neighbors vsan 10
```

```text
# These commands only show information
show fcdomain
show fcdomain domain-list vsan 10
show fcdomain vsan 10
```

!!! danger "Restarting a domain can stop traffic"
    - `fcdomain restart disruptive` stops data traffic on **every switch in the VSAN**.
      Most changes need it, including manually set domain IDs.
    - A **nondisruptive** restart still stops traffic **on that switch**. Cisco only allows
      it when you change a preferred ID to a static one, and the ID stays the same.
    - Before either one, get change approval and check that hosts have working paths through the
      other fabric. Contact Cisco support if you're not sure. See Cisco's [domain guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/system-management/cisco-mds-9000-nx-os-system-management-configuration-guide-9x/configuring_domain_parameters.html).

```bash
# Full zone database for a VSAN (pending + committed)
show zone vsan 10

# Active (enforced) zone configuration only
show zoneset active vsan 10

# Zone mode and status
show zone status vsan 10

# Check a specific device's zone memberships
show zone member pwwn <wwpn> vsan 10
show zone member device-alias <alias> vsan 10

# Check for pending uncommitted zone changes (enhanced mode)
show zone pending vsan 10
show zone pending-diff vsan 10
```

```bash
# IVR overall status
show ivr

# IVR VSAN topology
show ivr vsan-topology

# IVR zone database
show ivr zone
show ivr zoneset active

# IVR service group
show ivr service-group
```

```bash
# Create SPAN session
monitor session 1 source interface fc1/1 rx
monitor session 1 destination interface fc2/48   # dedicated SD port

# Remove suspension flag if present
no monitor suspend 1

# Check session status
show monitor session 1
show monitor session all
```

```bash
interface fc2/48
  switchport mode SD
  no shutdown
```

```bash
no monitor session 1

# Verify cleared
show monitor session all
```

```bash
# Capture 200 packets matching a specific host
ethanalyzer local interface mgmt capture-filter "host 192.168.1.50" limit-captured-frames 200

# Write capture to file on bootflash
ethanalyzer local interface mgmt capture-filter "host 192.168.1.50" write bootflash:mgmt-capture.pcap limit-captured-frames 500

# Copy pcap off-switch for Wireshark analysis
copy bootflash:mgmt-capture.pcap scp://<user>@<server>/<path>/
```

```bash
# Most recent entries
show logging last 50

# Full buffer
show logging

# Filter to specific severity (0=emergency, 2=critical, 3=error)
show logging | include "%ERR\|%CRIT\|%ALERT"

# Filter to specific interface
show logging | grep fc1/1

# Filter to zone-related events
show logging | grep -i zone

# Filter to FLOGI events
show logging | grep -i flogi
```

```bash
# Enable zone debug
debug zone all vsan 10

# Enable FLOGI debug
debug flogi all

# Enable FSPF debug
debug fspf all vsan 10

# Disable all debug
undebug all

# Confirm debug is cleared
show debug
```

```bash
terminal monitor     # send log to this terminal
debug zone all vsan 10
# Reproduce the issue
undebug all
terminal no monitor
```

```bash
# Redirect to bootflash (takes 5-10 minutes)
show tech-support > bootflash:tech-support-<hostname>-<date>.txt

# Copy off-switch
copy bootflash:tech-support-<hostname>-<date>.txt scp://<user>@<server>/<path>/
```

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
verify_resolution: "Verify resolution" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> verify_resolution: investigate
verify_resolution -> resolution
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

---

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable

---

## See also

- [Mds — Common Issues](../common-issues/)
- [Mds — Escalation](../escalation/)
- [Mds — Health Checks](../../operations/health-checks/)
