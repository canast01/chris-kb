---
tags:
  - operations
  - vmware
  - vxrail
description: "Daily and weekly health check routine for VxRail clusters. Covers VxRail Plugin node status, vSAN object health and resync, iDRAC hardware alarms..."
---
# VxRail — Health Checks

<div class="kb-summary">
Daily and weekly health check routine for VxRail clusters. Covers VxRail Plugin node status, vSAN object health and resync, iDRAC hardware alarms, capacity thresholds, and LCM bundle availability — with a single runnable sequence and alert threshold table.

*Applies to: VxRail 7.x / 8.x*
</div>

---

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Alert Threshold Table

![Alert Threshold Table](../../../../../assets/virtualization-vmware-vxrail-hc-alert-threshold-table.svg)

| Metric | Warning | Critical | Action |
|---|---|---|---|
| vSAN datastore used % | > 70% | > 80% | Add capacity or expand cluster |
| vSAN resync bytes (sustained > 1h) | > 0 bytes | Still growing | Investigate disk or node health |
| Online node count | < expected | < quorum | Investigate offline node immediately |
| iDRAC hardware faults | Warning severity | Critical severity | Open Dell support case |
| ESXi host disconnected from vCenter | Any disconnect | Stays disconnected > 5 min | Check management network and iDRAC |
| vSAN health checks failing | 1–2 non-critical | Any critical | Run full vSAN health; check disk groups |
| vCenter CPU/memory | > 80% | > 90% | Review VM placement and vCenter sizing |
| VxRail Manager VM availability | Degraded | Unreachable | Restore from backup; check cluster |

---

## Daily Health Checks

![Daily Health Checks](../../../../../assets/virtualization-vmware-vxrail-hc-daily-health-checks.svg)

### 1. VxRail Plugin — Node Status

![1. VxRail Plugin — Node Status](../../../../../assets/virtualization-vmware-vxrail-hc-1-vxrail-plugin-node-status.svg)

Open vCenter and navigate to: **Menu → VxRail → Cluster → Summary**

Check:

- All nodes show status **Online** (green)
- No nodes in **Error**, **Degraded**, or **Offline** state
- No active cluster alarms on the VxRail cluster object
- SupportAssist connectivity status is **Connected**

```bash
CA=/path/to/vxm-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# API check — all hosts healthy
curl -s --cacert "$CA" \
  -u mystic \
  "https://<vxm-ip>/rest/vxm/v1/hosts" | \
  python3 -c "
import sys, json
hosts = json.load(sys.stdin)
for h in hosts:
    print(h.get('esxi_hostname','?'), '-', h.get('health','?'))
"
```


```text title="Expected output"
vxrail-esx-01.lab.local - green
vxrail-esx-02.lab.local - green
vxrail-esx-03.lab.local - green
vxrail-esx-04.lab.local - green
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (7) Failed to connect to <vxm-ip> port 443: Connection refused` | Confirm VXM appliance is running and the IP address is correct; check network connectivity with `ping <vxm-ip>`. |
    | `error: 401 Unauthorized` | Check the user name and password. Use `curl -u mystic` and let curl ask for the password; curl builds the Authorization header itself. |
### 2. vSAN Health

![2. vSAN Health](../../../../../assets/virtualization-vmware-vxrail-hc-2-vsan-health.svg)

SSH to any ESXi node in the cluster:

```bash
# Cluster-level health (all checks pass = OK)
esxcli vsan health cluster get

# Detailed summary — look for any WARNING or ERROR
esxcli vsan health summary get

# Object resync — must be 0 Remaining Bytes for normal operation
esxcli vsan debug resync list

# Network test — all nodes should reach all nodes
esxcli vsan debug network test
```


```text title="Expected output"
Cluster Health Status: HEALTHY
Number of Hosts: 4
Number of Disk Groups: 4
Skyline Health: ENABLED

Health Check Summary
=====================
Component                          Status
---------------------------------  --------
vSAN Cluster                       HEALTHY
vSAN Object Repair Timer           HEALTHY
vSAN Disk Balance                  HEALTHY
vSAN Memory Pool                   HEALTHY
vSAN Network                       HEALTHY
vSAN Physical Disk                 HEALTHY

Resync Objects
==============
Object UUID                          Remaining Bytes    Status
------------------------------------  -----------------  ----------
52e3a1c4-1a2f-4c8a-9e7b-3f5d8b2a1c9  0                  Complete
7f2b9d1e-5c3a-4b8f-2e1d-6a4c8f3b2e5  0                  Complete
3c1f7a9e-2b5d-4a8c-1f3e-5b2a7d4c6e8  0                  Complete

Network Connectivity Test Results
===================================
Source Host              Target Host              Status    Latency (ms)
------------------------  ----------------------  --------  -----------
esx-vxrail-01.lab.local  esx-vxrail-02.lab.local  PASS      0.847
esx-vxrail-01.lab.local  esx-vxrail-03.lab.local  PASS      0.923
esx-vxrail-02.lab.local  esx-vxrail-04.lab.local  PASS      1.102
esx-vxrail-03.lab.local  esx-vxrail-04.lab.local  PASS      0.756
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `vSAN Cluster: UNHEALTHY — Check vSAN Object Repair Timer and Physical Disk status using esxcli vsan health cluster get, then resolve failed components before proceeding.` | Investigate component-specific failures and remediate disk/network issues. |
    | `Network test FAILED: Host esx-vxrail-02 cannot reach esx-vxrail-04 — Verify vSAN VMkernel port connectivity, check firewall rules for UDP 12345, and confirm all hosts have matching vSAN network configuration.` | Verify vSAN VMkernel adapters are on the same subnet and multicast is enabled. |
    | `Resync Objects: 2.5 TB Remaining Bytes — vSAN is actively resyncing data after a host failure or disk replacement.` | Wait for resync to complete (monitor with watch 'esxcli vsan debug resync list') or check host/disk status if resync stalls. |
In PowerCLI:

```powershell
# vSAN health summary from vCenter
Get-VsanClusterHealthSummary -Cluster "VxRail-Cluster" |
  Select-Object OverallHealth, OverallHealthDescription
```

### 3. iDRAC Hardware Health

![3. iDRAC Hardware Health](../../../../../assets/virtualization-vmware-vxrail-hc-3-idrac-hardware-health.svg)

Check each node's iDRAC for hardware alarms. SSH to each node's iDRAC IP:

```bash
# Get system info — look for any Status: Warning or Critical
racadm getsysinfo

# Last 20 system event log entries — look for new faults
racadm getsel | tail -20
```


```text title="Expected output"
System Information
==================
System Model: VxRail E560
System BIOS Version: 2.14.3
iDRAC Version: 5.10.20.00
Firmware Version: 4.2.1
System Status: OK
Power Status: On
Thermal Status: OK
Memory Status: OK
Storage Status: Warning
Network Status: OK

System Event Log (Last 20 entries):
2024-01-15 14:32:18 | SEL ID: 0x00F4 | Physical Drive 1.2.3 | Predictive Failure
2024-01-15 13:45:02 | SEL ID: 0x00F3 | Temperature Sensor CPU1 | Normal
2024-01-15 12:18:55 | SEL ID: 0x00F2 | Power Supply 1 | Normal
2024-01-15 11:05:33 | SEL ID: 0x00F1 | RAID Controller | Rebuild in Progress
2024-01-15 09:22:14 | SEL ID: 0x00F0 | System Boot | Completed Successfully
2024-01-15 08:10:47 | SEL ID: 0x00EF | Memory Module 3 | Correctable ECC Error
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `RACADM: ERROR: iDRAC IP <IP> is not responding` | Verify iDRAC network connectivity and ensure the management interface is configured with `racadm config -g cfgLanSecurity -o cfgIpStaticIpAddr <IP>`. |
    | `RACADM: ERROR: Access Denied. Insufficient privileges` | Sign in to the iDRAC (for example over SSH) as a user with the right iDRAC privileges. Don't pass a password on the command line. |
    | `RACADM: ERROR: Unable to parse response from iDRAC` | Restart the iDRAC service with `racadm racreset` and wait 2 minutes for it to fully initialize before retrying. |
In OMIVV (vCenter plugin): **Menu → OpenManage Integration → Hardware → Alarms** — verify no red or orange alerts.

### 4. vSAN Capacity

![4. vSAN Capacity](../../../../../assets/virtualization-vmware-vxrail-hc-4-vsan-capacity.svg)

```powershell
# Check vSAN datastore usage
Get-Datastore "vsanDatastore" | Select-Object Name,
    @{N="TotalGB"; E={[Math]::Round($_.CapacityGB)}},
    @{N="FreeGB"; E={[Math]::Round($_.FreeSpaceGB)}},
    @{N="UsedPct"; E={[Math]::Round((1 - $_.FreeSpaceGB/$_.CapacityGB)*100,1)}}
```

Alert if `UsedPct` exceeds **70%**. vSAN performance degrades above 70% as rebalancing becomes more frequent and slack capacity for rebuilds shrinks.

### 5. LCM Bundle Status

![5. LCM Bundle Status](../../../../../assets/virtualization-vmware-vxrail-hc-5-lcm-bundle-status.svg)

In vCenter: **VxRail Plugin → Lifecycle Management → Available Upgrades**

!!! danger "VxRail upgrade commands and status checks removed"
    Dell EMC's *VxRail RESTful API Cookbook* (August 2020, for versions 4.5.3x, 4.7.x and 7.0.x) says that `POST /rest/vxm/v1/lcm/upgrade` **starts an upgrade of the whole system**. It doesn't list a status check on that path. One old block could start an upgrade while someone was only checking its status. Check upgrades in VxRail Manager and vCenter. A failed, blank or unclear result **doesn't mean** nothing is running. If an upgrade is running, or you can't tell, don't cancel it, start another or restart anything. Contact the VxRail team and Dell support. If you used a real password in an old command or script, tell your security team. If an upgrade or other change is running, ask Dell support before you change it. The safety advice is general guidance, not a Dell procedure. Other versions weren't checked.

If a bundle is available, record it and plan an upgrade in the next maintenance window.

---

## Weekly Health Checks

![Weekly Health Checks](../../../../../assets/virtualization-vmware-vxrail-hc-weekly-health-checks.svg)

### ESXi Version Consistency

![ESXi Version Consistency](../../../../../assets/virtualization-vmware-vxrail-hc-esxi-version-consistency.svg)

All nodes in a VxRail cluster must run the same ESXi version and build. After any LCM upgrade, confirm consistency:

```powershell
# All hosts should show identical Version and Build
Get-VMHost | Select-Object Name,
    @{N="Version"; E={$_.Version}},
    @{N="Build"; E={$_.Build}} |
  Sort-Object Name | Format-Table -AutoSize
```

A mismatch means a node was skipped during LCM or a node was manually patched (not supported). Open a Dell support case if mismatch is unexplained.

### vSAN Storage Policy Compliance

![vSAN Storage Policy Compliance](../../../../../assets/virtualization-vmware-vxrail-hc-vsan-storage-policy-compliance.svg)

```powershell
# Check all VMs for policy compliance — flag any non-compliant
Get-VM | Get-SpbmEntityConfiguration |
  Select-Object Entity, StoragePolicy, ComplianceStatus |
  Where-Object {$_.ComplianceStatus -ne "compliant"} |
  Format-Table -AutoSize
```

### Node Hardware Summary

![Node Hardware Summary](../../../../../assets/virtualization-vmware-vxrail-hc-node-hardware-summary.svg)

```bash
# Run on each node — check BIOS and iDRAC firmware versions
racadm getversion -f bios
racadm getversion -f idrac

# Temperature and fan health
esxcli hardware sensor list --type Temperature | grep -i critical
esxcli hardware sensor list --type Fan | grep -i critical
```


```text title="Expected output"
BIOS Version=2.14.2
iDRAC Version=6.10.40.00

(no output — command completes silently)

(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `racadm: command not found` | Install Dell iDRAC tools or run this command directly on the iDRAC IP via SSH instead of the ESXi host. |
    | `Unable to parse objname _NIC.Embedded.1-1-1` | Restart the iDRAC service with `racadm racreset soft` and retry after 2 minutes. |
---

## Run This Routine

!!! danger "The old routine and host script were removed"
    They could treat a failed upgrade check as normal. The host script could say **"No critical sensors"** when its check had failed. They also used a password in the script and skipped certificate checks. Don't use saved or scheduled copies, or trust their past results. If one is your only alert, set up and test a replacement before you turn it off. Until then, check by hand. This is a general safety rule, not a Dell procedure.

1. In VxRail Manager and vCenter, check whether **any** upgrade or other change is running. If you can't tell, stop.
2. Check that **every expected host** is listed, connected and healthy. An empty or incomplete list **isn't a pass**.
3. Check **all** vSAN health results, data that's still syncing, free space and disks in vCenter.
4. Check alarms, hardware, time, DNS, networks, backups and cluster settings against Dell's guide.
5. Make sure there are tested backups on a **separate** system. Get approval, and have a plan in case something goes wrong.
6. If anything is blank, missing, faulty or unclear, **don't start**. Contact the VxRail team and Dell support.

---

## See also

- [VxRail — Common Issues](../../troubleshooting/common-issues/)
- [VxRail — Procedures](../procedures/)
- [VxRail — CLI Reference](../cli-reference/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
