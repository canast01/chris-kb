---
tags:
  - dell
  - operations
---
# SRDF/S — Procedures

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for
    your version.

*Applies to: Dell EMC Storage*

```d2
direction: down

s1: "Stop and check both arrays" {shape: rectangle}
s2: "Find the copy with the right data" {shape: rectangle}
s3: "Block writes to the other copy" {shape: rectangle}
s4: "Check the copy direction for every pair" {shape: rectangle}
s5: "Get approval for one action" {shape: rectangle}
s6: "Check the result before the next action" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
s5 -> s6
```

```bash
# Capture baseline state before the window
symrdf query -g <dgname> > /tmp/srdf_s_prechange_$(date +%Y%m%d_%H%M).txt
symcfg -sid <r1_sid> list -rdfg <rdf_group_number> >> /tmp/srdf_s_prechange_$(date +%Y%m%d_%H%M).txt
symrdf -sid <r1_sid> -rdfg <rdf_group_number> verify -synchronized
echo "Baseline captured at $(date)"
```


```text title="Expected output"
RDF Group Information
=====================
Group Number: 005
Group Name: PROD_RDF_GRP
R1 Device: 000AA (Symmetrix ID: 000123456789ABCD)
R2 Device: 000AA (Symmetrix ID: 000987654321DCBA)
RDF Mode: Synchronous
Link Status: Ready
Pair State: Synchronized
Number of Pairs: 247

Symmetrix ID: 000123456789ABCD
RDF Group: 005
RDF Mode: Synchronous
Devices in Group: 247
Synchronized Pairs: 247
Out-of-Sync Pairs: 0
Verification Status: PASS
Verification Time: 12.34 seconds
Baseline captured at Wed Jan 15 14:32:18 UTC 2025
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symrdf: Command not found` | Ensure EMC Solutions Enabler (SE) is installed and the `$SYMCLI_DIR/bin` directory is in your PATH. |
    | `Error: Invalid RDF group number <rdf_group_number>` | Replace `<rdf_group_number>` with an actual RDF group number (e.g., 005) that exists on the R1 Symmetrix array. |
    | `Permission denied writing to /tmp/srdf_s_prechange_*.txt` | Verify the user running the script has write permissions to `/tmp` or redirect output to a writable directory like `/var/tmp`. |

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

**After a failover, check these without changing anything:**

- If you can reach them, check **every device pair** on both arrays, and read the full
  results. **An error, empty result or missing pair doesn't mean healthy.** If you can't
  check one side, its state is unknown.
- Check that hosts **can't write to the other copy**, in a way you can prove.
- Match each disk's WWN and size, and check that every expected path works.
- Have the app owners check their data. **Being able to read a disk doesn't prove that the
  data is right.**

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

```bash
# Confirm current pair state before deciding resync direction
symrdf -g 10 query -detail

# Check how many invalid tracks need to be copied
symrdf -g 10 query -detail | grep -E "Invalid|Tracks"

# Confirm the RDF link is healthy before initiating
symcfg list -rdfg 10 -detail

# Estimate resync duration based on track count and link bandwidth
symstat -rdf -dir RF-1F -i 5 -c 2
```

```text title="Expected output"
Group Number: 10
    Pair Count: 4
    Group State: Synchronized
    Link State: Online
    RDF Mode: Synchronous
    Pair 0: (000AA-R1/000BB-R1) State: Synchronized
    Pair 1: (000AA-R2/000BB-R2) State: Synchronized
    Pair 2: (000AA-R3/000BB-R3) State: Synchronized
    Pair 3: (000AA-R4/000BB-R4) State: Synchronized

Invalid Tracks: 0
Total Tracks: 2097152

RDF Group: 10
    Link State: Online
    Link Speed: 8 Gbps
    Latency: 2.3 ms
    Utilization: 12%
    Last Health Check: 2024-01-15 14:32:18

Interval 1:
    RF-1F Write Pending: 0 KB
    RF-1F Read Pending: 0 KB
    RF-1F Throughput: 145.2 MB/s
Interval 2:
    RF-1F Write Pending: 0 KB
    RF-1F Read Pending: 0 KB
    RF-1F Throughput: 148.7 MB/s
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symrdf: Command not found` | Verify SymCLI is installed and the bin directory is in your PATH: `export PATH=$PATH:/opt/emc/SYMCLI/bin` |
    | `RDF Group 10 not found` | Confirm the group number exists with `symcfg list -rdfg all` and verify you have read permissions on the RDF configuration. |
    | `Link State: Offline` | Check physical connectivity and SAN fabric status with `symcfg list -rdfg 10 -detail` and contact network operations if the link remains down. |

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

```bash
# Poll pair state until all pairs show Synchronized
symrdf -g 10 query | grep -v Synchronized

# Track percentage complete (shown in SyncInProg state)
symrdf -g 10 query -detail

# Check link throughput during resync
symstat -rdf -i 10 -c 6

# Confirm completion: all pairs Synchronized, 0 tracks
symrdf -g 10 query -detail | grep "Invalid Tracks"
```

```text title="Expected output"
Pair#  State           RDF Mode  Consistency
0      SyncInProg(95%) Sync      Consistent
1      SyncInProg(87%) Sync      Consistent
2      Synchronized    Sync      Consistent
3      Synchronized    Sync      Consistent

Pair#  State           RDF Mode  Consistency  SyncInProg  Invalid Tracks
0      SyncInProg      Sync      Consistent   95%         0
1      SyncInProg      Sync      Consistent   87%         0
2      Synchronized    Sync      Consistent   —           0
3      Synchronized    Sync      Consistent   —           0

                Read MB/s  Write MB/s  Total MB/s  Latency(ms)
RDF Link 0      245.3      512.7       758.0       12.4
RDF Link 1      198.5      487.2       685.7       11.8
RDF Link 0      251.1      518.3       769.4       12.6
RDF Link 1      201.3      492.1       693.4       12.1
RDF Link 0      248.7      515.6       764.3       12.3
RDF Link 1      199.8      489.5       689.3       11.9

Invalid Tracks: 0
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symrdf: Command not found` | Verify Symmetrix CLI is installed and the $PATH includes the bin directory (typically `/opt/emc/SYMCLI/bin`). |
    | `SYMID not found in configuration` | Confirm the array ID is correct and the Symmetrix is discovered by running `symcfg list` first. |
    | `RDF group 10 not found` | Check that RDF group 10 exists on this array using `symrdf -g all query` to list all configured groups. |

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

```bash
# Step 1: Identify current pair states
symrdf query -g <dgname>

# Step 2: Check SRDF group port and link state
symcfg -sid <r1_sid> list -rdfg <rdf_group_number>

# Step 3: Check WAN RTT to DR site
ping -c 10 <dr_site_ip>

# Step 4: Check for any pairs that are not Synchronized
symrdf -sid <r1_sid> -rdfg <rdf_group_number> list -v | grep -v Synchronized

# Step 5: Pull write latency metrics from Unisphere for the past hour
# (Unisphere GUI: Performance > RDF Group > select group > Write Response Time)
```

```text title="Expected output"
RDF Pair Information
====================
Pair Number    R1 SID    R2 SID    R1 Dev    R2 Dev    State         Mode
0              000123456789  000987654321  0001      0001      Synchronized  Synchronous
1              000123456789  000987654321  0002      0002      Synchronized  Synchronous
2              000123456789  000987654321  0003      0003      Synchronized  Synchronous

RDF Group Information
====================
RDF Group Number: 1
Port: SE-4E:0
Link State: Up
Bandwidth: 10 Gbps
Distance: 450 km
Latency: 2.3 ms

PING 10.45.67.89 (10.45.67.89) 56(84) bytes of data.
64 bytes from 10.45.67.89: icmp_seq=1 time=2.31 ms
64 bytes from 10.45.67.89: icmp_seq=2 time=2.29 ms
64 bytes from 10.45.67.89: icmp_seq=3 time=2.32 ms
64 bytes from 10.45.67.89: icmp_seq=10 time=2.30 ms
--- 10.45.67.89 statistics ---
10 packets transmitted, 10 received, 0% packet loss, time 9045ms
rtt min/avg/max/stddev = 2.29/2.31/2.32/0.01 ms

(no output — all pairs synchronized)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symrdf: Cannot open RDF group <rdf_group_number> on array <r1_sid>` | Verify the RDF group number exists on the array using `symcfg -sid <r1_sid> list -rdfg` without specifying a group number. |
    | `ping: unknown host <dr_site_ip>` | Confirm the DR site IP address is correct and reachable from the source array's network interface. |
    | `symrdf query: No RDF pairs found for group <dgname>` | Ensure the device group name is spelled correctly and contains active SRDF pairs using `symrdf query -g` without filters. |
```bash
# Confirm all pairs are Synchronized
symrdf -sid <r1_sid> -rdfg <rdf_group_number> verify -synchronized

# Confirm group port states are Online
symcfg -sid <r1_sid> list -rdfg <rdf_group_number>

# Confirm WAN RTT is within baseline
ping -c 10 <dr_site_ip>

# Capture post-change state for the change ticket
symrdf query -g <dgname> > /tmp/srdf_s_postchange_$(date +%Y%m%d_%H%M).txt
```


```text title="Expected output"
Pair 0:
  TDEV: 000EE (RDF1)
  RDEV: 000EE (RDF1)
  State: Synchronized
  Link State: Online

Pair 1:
  TDEV: 000EF (RDF1)
  RDEV: 000EF (RDF1)
  State: Synchronized
  Link State: Online

Pair 2:
  TDEV: 000F0 (RDF1)
  RDEV: 000F0 (RDF1)
  State: Synchronized
  Link State: Online

RDF Group: 1
  Port: FA-4E (Online)
  Port: FA-5E (Online)
  Remote Port: FA-4E (Online)
  Remote Port: FA-5E (Online)

PING 10.45.120.88 (10.45.120.88) 56(84) bytes of data.
64 bytes from 10.45.120.88: icmp_seq=1 ttl=63 time=42.3 ms
64 bytes from 10.45.120.88: icmp_seq=2 ttl=63 time=41.8 ms
64 bytes from 10.45.120.88: icmp_seq=3 ttl=63 time=42.1 ms
64 bytes from 10.45.120.88: icmp_seq=4 ttl=63 time=43.2 ms
64 bytes from 10.45.120.88: icmp_seq=5 ttl=63 time=42.0 ms
...
--- 10.45.120.88 statistics ---
10 packets transmitted, 10 received, 0% packet loss, time 9045ms
rtt min/avg/max/stddev = 41.8/42.3/43.2/0.5 ms

(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symrdf: Cannot find specified RDF group` | Verify the RDF group number matches the configured group on the array using `symrdf -sid <r1_sid> list`. |
    | `PING: sendto: No route to host` | Confirm the DR site IP is reachable from the source array and that network routing/firewall rules permit ICMP traffic. |
## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** safe to run during business hours unless a step is marked ⚠ (causes interruption)
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Query SRDF/S Group Status

`symrdf -sid <sid> -rdfg <group> query` — shows all device pairs, RDF State (Synchronized/Failed Over/etc.), and track counts.

```bash
symrdf -sid <sid> -rdfg <group> query
```


```text title="Expected output"
Symmetrix ID: 000296900111
RDF Group: 001
Local Device: 0001E
Remote Device: 0001E
Remote Symmetrix ID: 000296900222
RDF Mode: Synchronous
Link Status: Ready
Pair State: Synchronized
Last Sync Time: 2024-01-15 14:32:18
Bytes Written: 1,847,293,456
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `SYMAPI Error: Could not connect to the Symmetrix` | Verify the Symmetrix ID is correct and the Symmetrix is online and reachable via the management network. |
    | `RDF Group <group> not found` | Confirm the RDF group number exists on this Symmetrix using `symrdf -sid <sid> list`. |
    | `SYMAPI Error: Insufficient privileges` | Run the command with appropriate credentials or ensure your user account has RDF query permissions in the VASA provider. |
## Verify WAN Latency Acceptability

Measure RTT between SRDF director ports; target <10ms. `symrdf -sid <sid> -rdfg <group> verifylink` — all paths healthy.

```bash
symrdf -sid <sid> -rdfg <group> verifylink
```


```text title="Expected output"
Verifying RDF link for SID 000123456789ABC, Group 0...
RDF Link Status: OPTIMAL
Local Director: 4e
Remote Director: 5e
Link State: SYNCED
Pair State: SYNCHRONIZED
Last I/O Time: 2024-01-15 14:32:47
Verification completed successfully.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symrdf: Command not found` | Ensure the EMC Solutions Enabler package is installed and the symcli binaries are in your PATH (check `which symcli`). |
    | `symrdf: Error: Invalid SID <sid>` | Replace `<sid>` with a valid 12-character hex SID from `symcfg list` output. |
    | `RDF Link Status: FAILED` | Check physical network connectivity between directors, verify SRDF licensing is active, and confirm the remote array is reachable with `symrdf -sid <sid> -rdfg <group> query`. |
## Perform a Planned Failover (Failover)

**Failover might not block R1 if its array isn't working.** There's no command to copy here. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

## Perform a Disaster Recovery Failover (Failover Force)

**Don't force a failover just because R1 can't be reached.** Its hosts could still be writing, so both copies could change. Contact Dell Support, and block R1 in a way you can check.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

## Fail Back After Recovery

**The wrong copy direction can destroy the newest data.** There's no command to copy here. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

## Suspend Replication (Planned Maintenance)

While replication is suspended, **R2 falls further behind if R1 keeps changing**. There's no command to copy here. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

## Check Bias Setting

`symrdf -sid <sid> -rdfg <group> query | grep -i bias` — identifies which site has preferred access during a split-brain scenario.

```bash
symrdf -sid <sid> -rdfg <group> query | grep -i bias
```


```text title="Expected output"
Symmetrix ID: 000123456789012
RDF Group: 001
RDF Mode: Synchronous
Bias: Write Bias
Local Bias: Enabled
Remote Bias: Disabled
Bias Direction: Local-to-Remote
Last Bias Change: 2024-01-15 14:32:18
Bias State: Active
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symrdf: Command not found` | Ensure the EMC Solutions Enabler package is installed and the symrdf binary is in your PATH; run `which symrdf` to verify. |
    | `SYMAPI Error (7) : Could not open the Symmetrix` | Verify the SID is correct and the Symmetrix array is accessible; check network connectivity and SYMAPI configuration with `symcfg list`. |
    | `RDF Group <group> not found` | Confirm the RDF group number exists on the array; list valid groups with `symrdf -sid <sid> list`. |
## Add Devices to an Existing SRDF/S Group

A new pair's first copy can **erase its target**. `addpair` isn't in Dell's 10.4 SRDF guide. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

## Remove Devices from SRDF/S Group

This **stops protecting those devices**, and doesn't show which copy has the right data. Get the app owners' approval, then follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

## Collect SRDF Performance Metrics

`symstat -sid <sid> -rdfg <group> -type rdf` — shows throughput, write pending count, and latency metrics for capacity planning.

```bash
symstat -sid <sid> -rdfg <group> -type rdf
```


```text title="Expected output"
Symmetrix ID: 000297123456789
RDF Group: 001
RDF Type: SRDF/S
Local Director: 4e
Remote Director: 5e
Link Status: Ready
Pair State: Synchronized
Consistency Group: cg_prod_001
Last Sync Time: 2024-01-15 14:32:18
Bytes Written: 1,847,293,952
Replication Lag: 0 ms
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symstat: Error - Invalid SID <sid>` | Replace `<sid>` with the actual Symmetrix ID (e.g., `000297123456789`). |
    | `symstat: Error - RDF group <group> not found` | Verify the RDF group number exists with `symrdf list -sid <sid>` and use the correct group ID. |
    | `symstat: Error - Symmetrix not responding` | Ensure the Symmetrix array is reachable and Solutions Enabler daemon is running with `sudo /opt/emc/SYMCLI/bin/stordaemon start`. |
---

## See also

- [Srdf S — Health Checks](../health-checks/)
- [Srdf S — CLI Reference](../cli-reference/)
- [Srdf S — Common Issues](../../troubleshooting/common-issues/)
