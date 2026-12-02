---
tags:
  - insightiq
  - netapp
  - networking
  - firewall
  - ports
  - monitoring
description: "Firewall port reference for NetApp InsightIQ. InsightIQ is a performance analytics tool that collects and displays performance data from PowerScale..."
---
# NetApp InsightIQ — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for NetApp InsightIQ. InsightIQ is a performance analytics tool that collects and displays performance data from PowerScale (Isilon) clusters. It runs as a virtual appliance and polls clusters over the management network.

*Applies to: NetApp InsightIQ 4.x (formerly Isilon InsightIQ)*
</div>
![NetApp InsightIQ — Ports and Network Requirements](../../../../../assets/storage-netapp-insightiq-architecture-ports.svg)

## Network Zones

```
┌──────────────────┐         ┌──────────────────────────────────────────────────────────────────────────┐
│  Admin Browsers  │──443───▶│  InsightIQ Virtual Appliance                                             │
└──────────────────┘         │  (Linux VM, runs PostgreSQL       │
                             │  + web service internally)        │
                             └──────────────┬───────────────────┘
                                            │
                                    8080 or 443 (outbound)
                                            │
                             ┌──────────────▼───────────────────┐
                             │  PowerScale / OneFS Cluster      │
                             │  (SmartConnect zone or           │
                             │   management IP)                 │
                             └──────────────────────────────────┘
```

## Inbound — Admin to InsightIQ

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 443 | TCP | Admin browsers | InsightIQ web UI (HTTPS) |
| 22 | TCP | Jump hosts | SSH — InsightIQ appliance OS access |

## InsightIQ to PowerScale (Outbound)

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 8080 | TCP | InsightIQ appliance | PowerScale SmartConnect / mgmt IP | OneFS platform API — performance data collection |
| 443 | TCP | InsightIQ appliance | PowerScale mgmt IP | Newer InsightIQ versions use HTTPS for platform API |

## InsightIQ to Support / Updates (Outbound)

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 443 | TCP | support.emc.com, netapp.com | Software updates and support registration |

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Admin browsers | InsightIQ appliance | 443 | Web UI — management network |
| InsightIQ appliance | PowerScale mgmt/SmartConnect | 8080 or 443 | API polling — required for data collection |

## Verify

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# From InsightIQ appliance — test PowerScale API reachability
curl -s -o /dev/null -w "%{http_code}" https://<powerscale-mgmt>:8080/platform/latest/

# From admin workstation — test InsightIQ UI
curl -s -o /dev/null -w "%{http_code}" https://<insightiq-ip>/

# From InsightIQ appliance — connectivity test to PowerScale
nc -zv <powerscale-mgmt-ip> 8080
```


```text title="Expected output"
200
200
Connection to 192.168.1.50 8080 port [tcp/*] succeeded!
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to 192.168.1.50 port 8080: Connection refused` | Verify the PowerScale management node is running and the API service is listening on port 8080 with `netstat -tlnp | grep 8080`. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `nc: getaddrinfo: Name or service not known` | Confirm the PowerScale management hostname or IP address is correct and resolvable from the InsightIQ appliance using `nslookup <powerscale-mgmt>` or `ping`. |
## See also

- [NetApp InsightIQ — Architecture](../how-it-works/)
- [Dell PowerScale — Ports](../../../dell/powerscale/architecture/ports.md)
- [NetApp ONTAP — Ports](../../ontap/architecture/ports.md)
