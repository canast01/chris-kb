---
tags:
  - operations
  - san
description: "Nexus Dashboard: Fabric Health Score, Endpoint Reachability, and Flow Telemetry reference covering Interpreting Health Score Changes, Endpoint..."
---
# Nexus Dashboard: Fabric Health Score, Endpoint Reachability, and Flow Telemetry

<div class="kb-summary">
Nexus Dashboard: Fabric Health Score, Endpoint Reachability, and Flow Telemetry reference covering Interpreting Health Score Changes, Endpoint Reachability, Flow Telemetry, Using Flow Data for Troubleshooting, Common Fabric Health Issues.

*Applies to: Cisco MDS · Nexus*
</div>

Flow telemetry fields:

| Field | Description |
|---|---|
| `src_ip` / `dst_ip` | Source and destination IP |
| `src_port` / `dst_port` | Transport layer ports |
| `protocol` | TCP, UDP, ICMP |
| `bytes` | Total bytes transferred |
| `latency_us` | Fabric latency in microseconds |
| `drop_count` | Packets dropped in fabric |

```d2
direction: right

using_flow_data_for_troubleshooting: "Using Flow Data for Troubleshooting" {shape: rectangle}
common_fabric_health_issues: "Common Fabric Health Issues" {shape: rectangle}
verify: "Verify" {shape: rectangle}

using_flow_data_for_troubleshooting -> common_fabric_health_issues
common_fabric_health_issues -> verify
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Using Flow Data for Troubleshooting

The old API examples here turned off certificate checks while sending a password, and some used addresses for the separate services in 3.x. **From 4.1.1, those services are part of one product.** Use the [API reference](https://developer.cisco.com/docs/nexus-dashboard/latest/) for your exact version. Keep certificate checks on, and treat a missing field as an error, not as zero.

## Common Fabric Health Issues

| Issue | Likely Cause | Fix |
|---|---|---|
| Health score drops after upgrade | Post-upgrade anomalies detected | Review anomalies; acknowledge known post-upgrade events |
| Endpoint shown as unreachable | ARP entry expired or NIC offline | Check physical connectivity and ARP table on leaf |
| Flow telemetry missing | Telemetry not configured on switches | Enable NetFlow/ERSPAN on fabric switches |
| Health score not updating | NDI service connectivity issue | Check NDI cluster status in Nexus Dashboard services page |
| Endpoint shown in wrong EPG | VM migrated but policy not followed | Check VMM integration policy and port-group mapping |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Nexus Dashboard: Fabric Alerts, Severity, Acknowledgement, and Notification Policies](alerts.md)
- [Cisco Nexus Dashboard — Operations Backup & Restore](backup-restore.md)
- [Cisco Nexus Dashboard — Operations CLI Reference](cli-reference.md)
- [Nexus Dashboard — Operations](index.md)
- [Nexus Dashboard — Architecture](../../architecture/)
- [Nexus Dashboard — Initial Deployment](../../deploy/)
- [Nexus Dashboard — Security](../../security/)
- [Cisco Nexus Dashboard — Troubleshooting](../../troubleshooting/)
