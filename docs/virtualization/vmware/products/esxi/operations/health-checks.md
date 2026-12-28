---
tags:
  - esxi
  - operations
  - vmware
  - vsphere-8
description: "Daily and weekly health runbook for ESXi hosts: hardware sensors, service status, storage paths, network uplinks, NTP sync, VIB compliance, and capacity..."
---
# ESXi — Health Checks

<div class="kb-summary">
Daily and weekly health runbook for ESXi hosts: hardware sensors, service status, storage paths, network uplinks, NTP sync, VIB compliance, and capacity thresholds — with a runnable command sequence and per-area deep-dive checks.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

```vegalite
{
  "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
  "title": {
    "text": "Health Checks \u2014 Thresholds",
    "fontSize": 13,
    "fontWeight": "normal"
  },
  "width": 480,
  "height": {
    "step": 26
  },
  "data": {
    "values": [
      {
        "metric": "Host CPU utilization",
        "zone": "Safe",
        "val": 70
      },
      {
        "metric": "Host CPU utilization",
        "zone": "Alert",
        "val": 30
      },
      {
        "metric": "Host memory utilization",
        "zone": "Safe",
        "val": 80
      },
      {
        "metric": "Host memory utilization",
        "zone": "Alert",
        "val": 20
      },
      {
        "metric": "Datastore free space",
        "zone": "Safe",
        "val": 80
      },
      {
        "metric": "Datastore free space",
        "zone": "Alert",
        "val": 20
      }
    ]
  },
  "mark": {
    "type": "bar",
    "cornerRadiusEnd": 3
  },
  "encoding": {
    "y": {
      "field": "metric",
      "type": "nominal",
      "axis": {
        "title": null,
        "labelLimit": 200
      },
      "sort": null
    },
    "x": {
      "field": "val",
      "type": "quantitative",
      "stack": "normalize",
      "axis": {
        "title": "Threshold boundary",
        "format": ".0%"
      }
    },
    "color": {
      "field": "zone",
      "type": "nominal",
      "scale": {
        "domain": [
          "Safe",
          "Alert"
        ],
        "range": [
          "#15803d",
          "#dc2626"
        ]
      },
      "legend": {
        "title": "Zone"
      }
    },
    "order": {
      "field": "zone",
      "sort": [
        "Safe",
        "Alert"
      ]
    },
    "tooltip": [
      {
        "field": "metric",
        "type": "nominal",
        "title": "Metric"
      },
      {
        "field": "zone",
        "type": "nominal",
        "title": "Zone"
      },
      {
        "field": "val",
        "type": "quantitative",
        "title": "Segment %",
        "format": ".0f"
      }
    ]
  }
}
```

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

Run these commands in sequence for a complete ESXi health snapshot. Each block can be pasted directly into an SSH session on the host or run via PowerCLI.

```bash
# 1. Verify ESXi version and build
vmware -vl

# 2. Host hardware summary — vendor, model, serial
esxcli hardware platform get

# 3. Network adapter (vmnic) status — check link state and speed
esxcli network nic list

# 4. VMkernel adapter list — IPs, MTU, enabled services
esxcli network ip interface list

# 5. Storage adapter health — HBAs, iSCSI, NVMe controllers
esxcli storage core adapter list

# 6. Storage paths — look for 'dead' state
esxcli storage core path list | grep -i dead

# 7. Datastore accessibility — mount state and capacity
esxcli storage filesystem list

# 8. NTP sync status
esxcli system ntp get
esxcli system time get

# 9. Host services — verify hostd, vpxa, fdm running
esxcli system process stats load get
/etc/init.d/hostd status
/etc/init.d/vpxa status
/etc/init.d/fdm status

# 10. Recent syslog errors
tail -100 /var/log/syslog.log | grep -iE "error|critical|warning"

# 11. Installed VIB count — baseline for patch drift detection
esxcli software vib list | wc -l
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `esxcli: command not found` | SSH into the ESXi host itself (enable SSH first under Host > Configure > System > Services); `esxcli` only exists in the ESXi shell, not on vCenter or your workstation. |

## Hardware Health

![Hardware Health](../../../../../assets/virtualization-vmware-esxi-hc-hardware-health.svg)

### Sensor Status

![Sensor Status](../../../../../assets/virtualization-vmware-esxi-hc-sensor-status.svg)

```bash
# Full hardware health summary (CPU, memory, fan, PSU, temperature)
esxcli hardware ipmi sdr list | grep -iE "critical|warning|nc"

# Specific component checks
esxcli hardware cpu list          # CPU package info
esxcli hardware memory get        # RAM installed
esxcli hardware pci list | grep -i "hba\|nic\|nvme"   # PCI devices

# Boot media S.M.A.R.T. check (USB/SD boot media or local SSD)
esxcli storage core device smart get -d <device-name>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unknown command or namespace 'hardware ipmi sdr'` | Verify IPMI is enabled in BIOS and the ESXi host has IPMI hardware support; if IPMI is not available, check hardware health in vCenter or the server's BMC instead. |

| Sensor category | Alert threshold | Action |
|---|---|---|
| CPU temperature | > 80°C | Check datacenter cooling, BIOS throttling |
| Memory ECC errors | Any correctable/uncorrectable | Replace DIMM; plan maintenance |
| Fan failure | Any fan speed = 0 or critical | Replace fan, monitor temperature |
| PSU redundancy | Redundancy lost | Replace failed PSU before primary fails |
| Boot media health | S.M.A.R.T. reallocated sectors > 0 | Schedule boot media replacement |

### Host Connection and Service Health

![Host Connection and Service Health](../../../../../assets/virtualization-vmware-esxi-hc-host-connection-and-service-health.svg)

```bash
# Check hostd (management daemon) — restart if unresponsive
/etc/init.d/hostd status
/etc/init.d/hostd restart        # only if genuinely unresponsive

# Check vpxa (vCenter agent) — needed for vCenter connectivity
/etc/init.d/vpxa status

# Check fdm (HA agent) — needed for vSphere HA
/etc/init.d/fdm status

# Confirm host is Connected in vCenter via PowerCLI
Get-VMHost | Select-Object Name, ConnectionState, PowerState
```

## Network Health

![Network Health](../../../../../assets/virtualization-vmware-esxi-hc-network-health.svg)

### Uplink and VMkernel

![Uplink and VMkernel](../../../../../assets/virtualization-vmware-esxi-hc-uplink-and-vmkernel.svg)

```bash
# Check all vmnic uplinks — Speed/Duplex should show link speed, not 0/Half
esxcli network nic list

# Check for packet errors and drops on each vmnic
esxcli network nic stats get -n vmnic0
esxcli network nic stats get -n vmnic1
# Look for: RX/TX errors > 0 or drops incrementing under load

# VMkernel adapter ping test — verify vMotion and vSAN vmk reachability
vmkping -I vmk1 <vmotion-gateway>
vmkping -I vmk2 -s 8972 <vsan-gateway>   # jumbo frame test for vSAN (MTU 9000)

# Check CDP/LLDP for physical switch confirmation
esxcli network vswitch dvs vmware list     # DVS attached uplinks
esxcli network vswitch standard list       # standard vSwitch uplinks
```

### MTU Validation

![MTU Validation](../../../../../assets/virtualization-vmware-esxi-hc-mtu-validation.svg)

```bash
# Test MTU end-to-end on vSAN VMkernel (9000 MTU required)
vmkping -I vmk2 -d -s 8972 <peer-vsan-vmk-ip>
# -d = don't fragment; -s 8972 = payload (8972 + 28 bytes header = 9000 MTU)
# Failure = MTU mismatch somewhere in the path
```

## Storage Health

![Storage Health](../../../../../assets/virtualization-vmware-esxi-hc-storage-health.svg)

### Path and Datastore Status

![Path and Datastore Status](../../../../../assets/virtualization-vmware-esxi-hc-path-and-datastore-status.svg)

```bash
# List all storage paths — dead paths require immediate attention
esxcli storage core path list | grep -E "State|Name" | grep -B1 -i dead

# Rescan storage adapters (if paths are stale)
esxcli storage core adapter rescan --all

# VMFS datastore health — check for ATS heartbeat errors
esxcli storage vmfs extent list

# Check datastore capacity (alert if < 20% free)
esxcli storage filesystem list | awk '{print $1, $4, $5}'
```

### APD/PDL Detection

![APD/PDL Detection](../../../../../assets/virtualization-vmware-esxi-hc-apd-pdl-detection.svg)

```bash
# Check vmkernel log for APD/PDL events in last 24 hours
grep -iE "APD|PDL|LostDevice" /var/log/vmkernel.log | tail -20

# Check for SCSI sense codes (reservation conflicts, path errors)
grep -i "H:0x0 D:0x2\|reservation" /var/log/vmkernel.log | tail -20
```

## Capacity and Performance

![Capacity and Performance](../../../../../assets/virtualization-vmware-esxi-hc-capacity-and-performance.svg)

### CPU and Memory

![CPU and Memory](../../../../../assets/virtualization-vmware-esxi-hc-cpu-and-memory.svg)

```bash
# Host CPU and memory usage via esxtop (batch mode, 1 sample)
esxtop -b -n 1 | head -30

# Via PowerCLI — all hosts in cluster
Get-VMHost | Select-Object Name, CpuUsageMhz, CpuTotalMhz, MemoryUsageGB, MemoryTotalGB |
  Format-Table -AutoSize

# Check for balloon/swap activity across all VMs on host
Get-VM | Get-Stat -Stat mem.vmmemctl.average,mem.swapped.average -MaxSamples 1 |
  Where-Object {$_.Value -gt 0} | Select-Object Entity, MetricId, Value
```

| Metric | Alert threshold | Action |
|---|---|---|
| Host CPU utilization | > 70% sustained (5 min avg) | Migrate VMs via DRS, add capacity |
| Host memory utilization | > 80% | Check balloon/swap; migrate or add RAM |
| VM balloon > 0 | Any VM ballooning | Host under memory pressure; migrate VM |
| VM swap > 0 | Any VM swapping | Critical — immediate VM migration needed |
| Datastore free space | < 20% | Extend datastore or migrate VMs |

## VIB and Patch Compliance

![VIB and Patch Compliance](../../../../../assets/virtualization-vmware-esxi-hc-vib-and-patch-compliance.svg)

```bash
# List all installed VIBs with version
esxcli software vib list

# Compare against baseline (requires vCenter with vLCM or VUM)
# vCenter → Lifecycle Manager → Hosts → select host → Check Compliance

# Check acceptance level (should be PartnerSupported or higher for production)
esxcli software acceptance get

# Check for any VIBs installed outside of vLCM baseline
esxcli software vib list | grep -v "VMware\|Broadcom\|Dell\|HPE\|Cisco"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to connect to the local hostd agent` | **Don't run `services.sh restart` or restart the host to fix this.** That restarts every management service, and a host restart stops its VMs. If vSAN is involved, it could also make data unavailable. Check the host and its VMs in vCenter, and follow Broadcom's guide to restart **one** management agent, with approval. If it still fails, contact Broadcom support. |

## Health Checklist

![Health Checklist](../../../../../assets/virtualization-vmware-esxi-hc-health-checklist.svg)

- [ ] All hosts Connected and PoweredOn in vCenter
- [ ] No hardware health warnings or critical sensor alerts
- [ ] All storage paths active — no dead paths (`grep -i dead` returns empty)
- [ ] All vmnic uplinks connected and running at expected speed
- [ ] NTP running and synchronized (`esxcli system ntp get` shows enabled=true, server reachable)
- [ ] No APD/PDL events in vmkernel.log in past 24 hours
- [ ] hostd, vpxa, fdm services all running
- [ ] Host CPU utilization < 70% sustained
- [ ] Host memory utilization < 80%; no VM balloon or swap
- [ ] All datastores > 20% free space
- [ ] No unexpected maintenance mode hosts
- [ ] VIB compliance matches vLCM baseline (no patch drift)

---

## See also

- [ESXi — Common Issues](../../troubleshooting/common-issues/)
- [ESXi — Procedures](../procedures/)
- [ESXi CLI Reference](../cli-reference/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
