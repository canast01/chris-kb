---
tags:
  - vmware
  - vcenter
  - esxi
  - vsan
  - nsx
  - operations
  - vsphere-8
search:
  boost: 2
description: "Start-of-shift health check sequence for a VMware SDDC environment. Run these checks in order — vCenter → ESXi cluster → vSAN → NSX → Aria Operations..."
---
# VMware — Morning Health Check

<div class="kb-summary">
Start-of-shift health check sequence for a VMware SDDC environment. Run these checks in order — vCenter → ESXi cluster → vSAN → NSX → Aria Operations. Each section takes 2–5 minutes. The full routine should complete in under 20 minutes.

*Applies to: vSphere 7.x / 8.x*
</div>

---

```d2
direction: down

1_vcenter: "1. vCenter" {shape: rectangle}
2_esxi_cluster: "2. ESXi Cluster" {shape: rectangle}
3_vsan: "3. vSAN" {shape: rectangle}
4_nsx: "4. NSX" {shape: rectangle}
5_aria_operations: "5. Aria Operations" {shape: rectangle}
signoff_checklist: "Sign-off Checklist" {shape: rectangle}

1_vcenter -> 2_esxi_cluster: uses
2_esxi_cluster -> 3_vsan: uses
3_vsan -> 4_nsx: uses
4_nsx -> 5_aria_operations: uses
5_aria_operations -> signoff_checklist: uses
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## 1. vCenter

**Goal:** services healthy, no critical alarms, backup current.

```bash
# SSH to VCSA or use vCenter Shell
service-control --status --all
```

**Expected output:** Two lists, `Running` and `Stopped`. These are normally stopped if you don't use them: `vmcam`, `vmware-imagebuilder`, `vmware-netdumper`, `vmware-rbd-watchdog`, `vmware-vcha` ([KB 328009](https://knowledge.broadcom.com/external/article/328009)). If another service has stopped, read its log, then start it:

```bash
service-control --start <service-name>
```

Check alarms in vSphere Client: **Home → Alarms → All Alarms** — filter to `Critical`. Any critical alarm here blocks the rest of the routine until acknowledged or resolved.

Verify backup:

```bash
# Best: open https://<vcenter-fqdn>:5480, then Backup. Look at the list of backups
# Did it fail? Read the end of the log
tail -50 /var/log/vmware/applmgmt/backup.log
```

**Expected output:** the newest backup in the list is less than 24 hours old, and it succeeded. Broadcom uses this log to find out why a backup failed ([KB 415665](https://knowledge.broadcom.com/external/article/415665)).

**Escalate if:** A needed service doesn't start · Last backup > 24 h ago · Critical alarms present.

---

## 2. ESXi Cluster

**Goal:** all hosts connected, cluster features active, NTP in sync.

Open **vSphere Client → Hosts and Clusters → \<cluster\>**. Confirm:

- All hosts show status **Connected** (green)
- No hosts in **Maintenance Mode** unexpectedly
- **HA Status** — green, admission control satisfied
- **DRS Status** — Fully Automated, no migration recommendations pending > 1 hour

Check NTP across hosts (PowerCLI):

```powershell
Get-VMHost | Select Name, @{N='NTP';E={($_ | Get-VMHostNtpServer) -join ', '}}, `
  @{N='TimeDrift';E={(Get-View $_.Id).Config.DateTimeInfo.SystemClockResolution}}
```

**Expected output:** All hosts show NTP servers configured, no host drift > 5 seconds.

Check for host hardware warnings:

```powershell
Get-VMHost | Get-View | Select Name, @{N='HWStatus';E={$_.OverallStatus}} |
  Where-Object HWStatus -ne 'green'
```

**Expected output:** No output (all green).

**Escalate if:** Any host disconnected · HA admission control breached · NTP drift > 30 s on any host · Hardware status yellow/red.

---

## 3. vSAN

**Goal:** health green, no degraded objects, capacity safe, no stuck resync.

```bash
# SSH to any ESXi host in the vSAN cluster
esxcli vsan health cluster get | grep -v "Green\|green" | grep -v "^$"
```

**Expected output:** No output (all checks green). Any non-green line needs investigation.

Check object health:

```bash
esxcli vsan debug object list | grep -v "state:healthy" | head -20
```

**Expected output:** No output, or only objects in `state:resyncing` (acceptable if resync is making progress).

Check capacity:

```bash
esxcli vsan storage list | grep -E "Used Capacity|Total Capacity"
```

**Expected output:** Used capacity < 70% of total. At 70% set a ticket; at 80% escalate immediately.

Check resync throughput (if objects are resyncing):

```powershell
# vSphere Client: Cluster → Monitor → vSAN → Resyncing Objects
# Must show progress (bytes remaining decreasing over 5 min intervals)
```

**Escalate if:** Any object in ABSENT or DEGRADED state · Capacity ≥ 80% · Resync stuck (no progress > 30 min) · Health check not green after 2 attempts.

---

## 4. NSX

**Goal:** managers reachable, edges up, BGP established, DFW baseline unchanged.

Check Manager cluster health (NSX UI: **System → Overview**):

- All three NSX Manager nodes: **Active** (green)
- Management cluster status: **Stable**

Check Edge nodes:

```bash
# NSX Manager → Fabric → Nodes → Edge Transport Nodes
# Each Edge: Status = Up, BFD = Up, Tunnel = Up
```

Check BGP sessions (NSX UI or API):

```bash
# NSX Manager → Networking → Tier-0 Gateways → <T0> → BGP → Neighbors
# All BGP neighbors: State = Established
```

Spot-check DFW rule count (should not have changed overnight):

```bash
CA=/path/to/nsx-mgr-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin https://<nsx-mgr>/api/v1/firewall/sections \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'DFW sections: {d[\"result_count\"]}')"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

**Expected output:** DFW section count matches previous day. An unexpected increase may indicate a runaway automation job.

**Escalate if:** Any NSX Manager node not active · Any Edge node down · BGP session not Established · DFW count changed unexpectedly by > 5.

---

## 5. Aria Operations

**Goal:** alert count normal, no new capacity breaches, log ingestion healthy.

Open **Aria Operations → Alerts → Active Alerts**. Confirm:

- Active alert count is within normal range (establish a baseline for your environment; flag if > 20% above 7-day average)
- No **Capacity Remaining** alerts on vSAN, hosts, or datastores
- No **Certificate Expiry** alerts within 30 days

Check Aria Operations for Logs:

- **Aria Logs → Overview** — ingestion rate normal (within ±30% of 7-day average)
- No agents showing as disconnected

Check Aria Operations adapters:

```text
Aria Ops → Administration → Solutions → Collection State
```

**Expected output:** All adapters show **Data Receiving** in last 5 minutes.

**Escalate if:** Alert storm (sudden spike > 50 alerts in 1 hour) · Capacity alert on any cluster · Log ingestion dropped to zero · Any adapter not collecting for > 15 min.

---

## Sign-off Checklist

Copy this block into your shift log after completing the check:

```text
Date/Time : _______________
Completed by : _______________

1. vCenter    ☐ Clean  ☐ Issues: _______________________
2. ESXi       ☐ Clean  ☐ Issues: _______________________
3. vSAN       ☐ Clean  ☐ Issues: _______________________
4. NSX        ☐ Clean  ☐ Issues: _______________________
5. Aria Ops   ☐ Clean  ☐ Issues: _______________________

Overall status : ☐ All clear  ☐ Monitoring  ☐ Incident open (ticket: ______)
```

---

## See also

- [vCenter — Operations](../../products/vcenter/operations/) — detailed vCenter CLI and service reference
- [vSAN Cluster Health Internals](../../internals/vsan-cluster-health/) — object state machine and resync mechanics
- [NSX Data Plane Internals](../../internals/nsx-data-plane/) — TEP, BFD, DFW fast path
- [Runbooks](../runbooks/) — step-by-step procedures for specific operational tasks
- [Scenarios — Issues](../../topics/scenarios/) — cross-product troubleshooting playbooks

---

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
