---
tags:
  - dell-unity
  - dell
  - networking
  - firewall
  - ports
  - storage
description: "Firewall port reference for Dell Unity XT storage arrays. Covers Unisphere management, NFS, SMB, iSCSI, and Unity native replication."
---
# Dell Unity — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for Dell Unity XT storage arrays. Covers Unisphere management, NFS, SMB, iSCSI, and Unity native replication.

*Applies to: Dell Unity XT / Unity 500 / UnityOS 5.x*
</div>
![Dell Unity — Ports and Network Requirements](../../../../../assets/storage-dell-unity-architecture-ports.svg)

## Inbound — Management

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 443 | TCP | Admin workstations | Unisphere for Unity web UI and REST API |
| 22 | TCP | Jump hosts | SSH — Unity Unisphere CLI (uemcli) |
| 80 | TCP | Clients | HTTP — redirects to 443 |
| 161 | UDP | Monitoring | SNMP polling |
| 8443 | TCP | vCenter | VASA storage provider |
| 22, 80, 443 | TCP | Secure Connect Gateway | Remote support, if you allow it |

## Outbound

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 162 | UDP | SNMP receiver | SNMP traps |
| 514 | UDP | Syslog server | Syslog forwarding |
| 123 | UDP | NTP | Time sync |
| 25 | TCP | SMTP relay | Alert email |
| 9443 | TCP | Secure Connect Gateway | Alerts and heartbeats, if you use a gateway. See [Dell AIOps — Ports](../../dell-aiops/architecture/ports.md) |

## Data Protocols

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 2049 | TCP/UDP | NFS clients | NFS file access |
| 111 | TCP/UDP | NFS v3 clients | rpcbind |
| 445 | TCP | SMB clients | SMB file access |
| 3260 | TCP | iSCSI initiators | iSCSI block storage |

## Replication

| Port | Protocol | Between | Purpose |
|---|---|---|---|
| 443 | TCP | Management address ↔ management address | Setup and control, for both types |
| 5085 | TCP | Async: replication interfaces. Sync: sync replication management addresses | Replication |
| 5086 | TCP | The same addresses as 5085 | **Needed from OE 5.5.0** |
| 8888 | TCP | Replication interfaces | Async replication only |

These come from Dell article 000009368. **Older versions of this page left out 5085 and 5086.** Sync replication also needs Fibre Channel between the systems.

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Admin clients | Unity mgmt IP | 443, 22 | Unisphere UI and CLI |
| NFS clients | Unity NFS data IPs | 2049, 111 | NFS |
| SMB clients | Unity SMB data IPs | 445 | SMB |
| iSCSI hosts | Unity iSCSI ports | 3260 | Block |
| Unity A | Unity B | 443, 5085, 5086, 8888 | Replication. See the table above for which addresses |

## Verify

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# From admin workstation — test Unisphere
curl -s -o /dev/null -w "%{http_code}" https://<unity-mgmt-ip>/api/types/basicSystemInfo/instances

# From NFS client
showmount -e <unity-nfs-ip>

# From iSCSI host
iscsiadm -m discovery -t sendtargets -p <unity-iscsi-ip>:3260
```

## See also

- [Dell Unity — Architecture](how-it-works.md)
- [Dell PowerStore — Ports](../../powerstore/architecture/ports.md)
