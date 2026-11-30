---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "SRDF/S troubleshooting: synchronous link failures, invalid track accumulation, host I/O impact during link faults, symrdf failover under failure, and..."
---
# SRDF/S — Common Issues

<div class="kb-summary">
SRDF/S troubleshooting: synchronous link failures, invalid track accumulation, host I/O impact during link faults, `symrdf failover` under failure, and escalation.

*Applies to: SRDF/S*
</div>

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for
    your version.

![SRDF/S — Common Issues](../../../../../assets/storage-dell-srdf-s-troubleshooting-common-issues.svg)

> Part of the [SRDF/S Troubleshooting](index.md) reference.

SRDF/S issues typically manifest as pair state transitions away from `Synchronized`, elevated host write latency, or unexpected failover splits. Because SRDF/S is synchronous, any WAN degradation **directly impacts production write latency** — treat RTT increases above 5ms as a storage incident, not purely a network event.

Always collect `symrdf query -g <group> -v` and array event logs before engaging Dell support.

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
linkdown_recovery_decision_tree: "Link-Down Recovery Decision Tree" {shape: rectangle}
pair_in_invalid_state: "Pair in `Invalid` State" {shape: rectangle}
pair_in_split_state: "Pair in `Split` State" {shape: rectangle}
isl_fcip_link_failure: "ISL / FCIP Link Failure" {shape: rectangle}
unintended_failover_during_maintenan: "Unintended Failover During Maintenance" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> linkdown_recovery_decision_tree: investigate
symptom -> pair_in_invalid_state: investigate
symptom -> pair_in_split_state: investigate
symptom -> isl_fcip_link_failure: investigate
symptom -> unintended_failover_during_maintenan: investigate
diagnostic_flow -> resolution
linkdown_recovery_decision_tree -> resolution
pair_in_invalid_state -> resolution
pair_in_split_state -> resolution
isl_fcip_link_failure -> resolution
unintended_failover_during_maintenan -> resolution
```

## Diagnostic Flow

```d2
direction: right

D1: "D1" {shape: rectangle}
R1: "See Link-Down Recovery —\nCheck physical link then resume" {shape: rectangle}
R2: "See Link-Down Recovery —\nResume pair after link restored" {shape: rectangle}
D2: "D2" {shape: rectangle}
R3: "See Link-Down Recovery —\nEscalate to network team" {shape: rectangle}
R4: "See Common Issues —\nPair in Consistent state: monitor" {shape: rectangle}
D3: "D3" {shape: rectangle}
R5: "See ISL / FCIP Link Failure —\nRestore link then resync pair" {shape: rectangle}
R6: "See Root Causes —\nFCIP MTU mismatch or GRE overhead" {shape: rectangle}
D4: "D4" {shape: rectangle}
R7: "See Pair in Split State —\nConfirm authoritative side" {shape: rectangle}
R8: "See Unintended Failover —\nSuspend before maintenance" {shape: rectangle}
D5: "D5" {shape: rectangle}
R9: "See Invalid State —\nResync R1 to R2" {shape: rectangle}
R10: "See Invalid State —\nFailback from R2: engage Dell Support" {shape: rectangle}
S: "What is the symptom?" {shape: rectangle}
B1: "B1" {shape: rectangle}
B2: "B2" {shape: rectangle}
B3: "B3" {shape: rectangle}
B4: "B4" {shape: rectangle}
B5: "B5" {shape: rectangle}

D1 -> R1
D1 -> R2
D2 -> R3
D2 -> R4
D3 -> R5
D3 -> R6
D4 -> R7
D4 -> R8
D5 -> R9
D5 -> R10
```

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

## Link-Down Recovery Decision Tree

```d2
direction: down

s1: "Stop and check both arrays" {shape: rectangle}
s2: "Find the copy with the right data" {shape: rectangle}
s3: "Block writes to the other copy" {shape: rectangle}
s4: "Check the copy direction" {shape: rectangle}
s5: "Get approval and expert help" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

---

## Pair in `Invalid` State

**Symptom:** Pair state shows `Invalid` — typically after an unresolved split or an earlier failover that was not cleanly restored.

```bash
# Check the event log for the event that caused the Invalid state
symevent -sid <r1_sid> list -last 30 | grep -i "SRDF\|Invalid\|failover"
```


```text title="Expected output"
Event ID    Timestamp            Severity  Message
12847       2024-01-15 14:32:18  WARNING   SRDF link down on director 4e
12851       2024-01-15 14:32:45  CRITICAL  Invalid state detected on RDF pair
12856       2024-01-15 14:33:02  ERROR     SRDF failover initiated for device 0ABC
12860       2024-01-15 14:33:15  WARNING   SRDF link recovery in progress
12865       2024-01-15 14:34:22  CRITICAL  Invalid state cleared after failover
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symevent: command not found` | Ensure the Symmetrix management tools are installed and the PATH includes the bin directory (typically `/opt/emc/SYMCLI/bin`). |
    | `SYMCLI_CONNECT error: Could not connect to the Symmetrix` | Verify the R1 SID is correct and the Symmetrix engine is reachable via the management network. |
    | `grep: (standard input) is empty` | Run `symevent -sid <r1_sid> list -last 100` without grep first to confirm events exist in the log. |
**Resolution (R1 is authoritative — no real failover occurred):**

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

**Resolution (R2 has the latest data — a real failover occurred):**

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

**Do not resync or restore without first confirming which side has the authoritative data.** An incorrect resync will permanently overwrite data.

---

## Pair in `Split` State

A `Split` state means both R1 and R2 are R/W and data is diverging. This is normal during a planned failover but is an incident if unexpected.

```bash
# Check when the split occurred
symevent -sid <r1_sid> list -last 24h | grep -i "split\|SRDF"

# Identify which side has writes since the split
symdev -sid <r1_sid> show <dev_id> | grep "Modified"
symdev -sid <r2_sid> show <dev_id> | grep "Modified"
```


```text title="Expected output"
Timestamp                Event                                    Severity
07/15/2024 14:32:18 UTC  SRDF/S Split initiated on device 0001    Warning
07/15/2024 14:32:45 UTC  SRDF/S Split completed on device 0001    Info
07/15/2024 14:33:02 UTC  SRDF link established R1->R2             Info
07/15/2024 15:47:19 UTC  SRDF/S Resync started on device 0001     Info

                                    Device 0001
Modified                            07/15/2024 15:48:33 UTC (R1 Side)

                                    Device 0001
Modified                            07/15/2024 14:31:55 UTC (R2 Side)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid SID <r1_sid>` | Replace `<r1_sid>` with the actual R1 array SID (e.g., `000123456789`). |
    | `Error: Device <dev_id> not found in this array` | Verify the device ID exists on the specified array using `symdev -sid <r1_sid> list`. |
**Never re-establish a split pair without application team sign-off.** Restoring R1 overwrites any R2 writes made during the split period and vice versa.

---

## ISL / FCIP Link Failure

**Symptom:** SRDF link is down; pairs move to `Suspended` or `Write Disabled`.

```bash
# Check SRDF director port state
symcfg -sid <r1_sid> list -dir all -v | grep -E "RDF|Port|State"

# From SAN switch (Cisco MDS)
show fcip session
show port-channel summary  # if using port-channel
show interface gigabitEthernet X/X

# From Brocade
portshow <port>
portcfgshow  # check FCIP port config
```


```text title="Expected output"
Director ID: 4a                    State: Online
Port 0: RDF1                       State: Online
Port 1: RDF2                       State: Online
Port 2: RDF3                       State: Online
Port 3: RDF4                       State: Online

FCIP Session Information:
Session ID: 1              Status: Up              Remote IP: 192.168.50.10
Session ID: 2              Status: Up              Remote IP: 192.168.50.11
Packets Sent: 4521847     Packets Received: 4521802     Errors: 0

Port-Channel 10 is up
  Members in this channel: Gi1/1, Gi1/2, Gi1/3, Gi1/4
  Port-channel is in Layer 3 mode

GigabitEthernet1/1 is up, line protocol is up
  MTU 1500 bytes, BW 1000000 Kbit/sec
  Encapsulation ARPA, loopback not set
  Last input 00:00:02, output 00:00:01

portName=4,0  portState=Online  portSpeed=16Gb
portName=4,1  portState=Online  portSpeed=16Gb
portName=4,2  portState=Offline portSpeed=16Gb
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symcfg: Command not found` | Verify Symmetrix CLI is installed and $PATH includes the SymCLI bin directory (typically `/opt/emc/SYMCLI/bin`). |
    | `FCIP Session Information: No entries found` | Confirm FCIP tunnels are configured on the switch and check that remote director IP is reachable via `ping` from the switch management interface. |
    | `portState=Offline` | Verify the physical cable is connected, the remote director port is online, and check for link errors with `portcfgshow` to identify speed/duplex mismatches. |
**Recovery after link restoration:**

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

---

## Unintended Failover During Maintenance

**Cause:** Maintenance was performed without declaring a maintenance window; SRDF monitors triggered automatic protection responses.

**Prevention:**

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

---

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable

---

## See also

- [Srdf S — Diagnostics](../diagnostics/)
- [Srdf S — Escalation](../escalation/)
- [Srdf S — Health Checks](../../operations/health-checks/)
