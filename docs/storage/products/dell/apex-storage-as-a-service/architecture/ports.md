---
tags:
  - apex
  - dell
  - storage-as-a-service
  - networking
  - firewall
  - ports
description: "Network rules for Dell Secure Connect Gateway 5.x Virtual Edition, plus links to the port pages for each array."
---
# Dell APEX Storage as a Service — Ports and Network Requirements

<div class="kb-summary">
Network rules for Dell Secure Connect Gateway 5.x Virtual Edition, plus links to the port pages for each array.

*Applies to: Dell APEX Block Storage / File Storage / Object Storage*
</div>
![Dell APEX Storage as a Service — Ports and Network Requirements](../../../../../assets/storage-dell-apex-storage-as-a-service-architecture-ports.svg)

!!! warning "Check the guide for your version"
    These rules are for **Secure Connect Gateway (SCG) 5.x Virtual Edition**. Arrays
    that connect to Dell directly may need different rules. Before you change a
    firewall, check the current guide: [SCG network requirements](https://www.dell.com/support/manuals/en-us/secure-connect-gateway/scg_5.x_ve_dg/network-requirements?guid=guid-03059beb-a359-41d8-ac6b-5f7ff9853401&lang=en-us).

## Secure Connect Gateway

| Port | Protocol | Direction | Destination or use | Required? |
|---|---|---|---|---|
| 443 | HTTPS | SCG to Dell | Registration, alerts and remote support | **Yes** |
| 8443 | MQTT over TLS | SCG to Dell | Remote support, messages and inventory | **Yes** |
| 5700 | HTTPS | Admin browser to SCG | SCG web page | **Yes** |
| 990 | FTPS | SCG to Dell | Backup route for alerts if file transfer over 443 isn't available | Not marked as required |
| 25 | SMTP | SCG to your mail server | Email | Not marked as required |
| 8443 or 8888 | HTTPS or HTTP | SCG to Policy Manager | 8443 uses TLS and 8888 doesn't | Not marked as required |

Limit port 5700 to your admin network. Use the SCG Support Matrix for the ports between
SCG and each array.

## Dell servers

SCG must reach these servers on **both 443 and 8443**:

| Group | IPv4 | IPv6 |
|---|---|---|
| Enterprise | `esrs3-core.emc.com`, `esrs3-coredr.emc.com` | `srs-1-v6.dell.com` |
| Global access | `esr3gduprd01` to `06`, `esr3ghoprd01` to `06`, `esr3gscprd01` to `06`, `esr3gckprd01` to `12` and `esr3gspprd01` to `06`, all ending in `.emc.com` | `SRSgduprd01-v6` to `06-v6` and `SRSghoprd01-v6` to `06-v6`, all ending in `.dell.com` |

Copy the full server names from Dell's guide, because the list can change.

## Network rules

- Don't decrypt TLS traffic between SCG and Dell. If a proxy decrypts traffic, add all
  of these servers to its exclusion list.
- Use a fixed IP address, not DHCP, and set at least one DNS server.
- NAT is supported only between SCG and Dell, not between SCG and the arrays.
- PAT isn't supported for the IP addresses of the arrays that SCG manages.

## Data ports

Host and data ports depend on the array, so use its own page:

- [Dell PowerStore: Ports](../../powerstore/architecture/ports.md)
- [Dell PowerScale: Ports](../../powerscale/architecture/ports.md)
- [Dell ECS: Ports](../../ecs/architecture/ports.md)

---

## See also

- [Dell APEX — Architecture](../how-it-works/)
- [Dell AIOps — Ports](../../dell-aiops/architecture/ports.md)
- [Dell PowerStore — Ports](../../powerstore/architecture/ports.md)
