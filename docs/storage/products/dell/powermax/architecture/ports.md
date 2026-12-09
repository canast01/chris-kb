---
tags:
  - powermax
  - dell
  - vmax
  - networking
  - firewall
  - ports
  - storage
description: "Dell PowerMax ports: what to confirm in Dell's Security Configuration Guide for Unisphere, Solutions Enabler client/server, SRDF and support connectivity; iSCSI uses the standard port 3260."
---
# Dell PowerMax — Ports and Network Requirements

<div class="kb-summary">
Network ports for Dell PowerMax: the Solutions Enabler guides we have don't list management or replication ports, so this page lists what to confirm in Dell's PowerMax Security Configuration Guide, plus the standard iSCSI port.

*Applies to: PowerMax 2500 / 8500 / PowerMaxOS 10.x*
</div>

![Dell PowerMax — Ports and Network Requirements](../../../../../assets/storage-dell-powermax-architecture-ports.svg)

## Before you begin

<!-- b1-pm2 -->
We checked Dell's **Solutions Enabler 10.5 Array Controls and Management**, **SE 10.4 SRDF Family** and **SE 10.0
SnapVX** CLI guides and the Unisphere 10.1 release notes: none of them lists network ports. Earlier versions of this
page gave port numbers for Unisphere, Solutions Enabler and SRDF that we couldn't check, so they've been removed. Get
the list for your versions from Dell's **PowerMax Security Configuration Guide** before you write firewall rules.

## What to Confirm

| Traffic | Between | Confirm in Dell's documents |
|---|---|---|
| Unisphere for PowerMax (browser and REST API) | Admin workstations and Unisphere | The HTTPS port your Unisphere version uses |
| Solutions Enabler client/server | SYMCLI clients and the Solutions Enabler server | The server port configured for your setup |
| SRDF links | The two arrays | SRDF over Fibre Channel or GigE, from the SRDF guide and your design |
| Support connectivity | The array or Unisphere and Dell | Secure Connect Gateway requirements |
| Monitoring | Unisphere and your SNMP, syslog and NTP servers | Ports set in Unisphere |

## iSCSI

iSCSI hosts use the standard iSCSI port, **TCP 3260**, to the array's iSCSI target addresses. From a Linux host:

```text
iscsiadm -m discovery -t sendtargets -p <powermax-iscsi-ip>:3260
```

## Verify

- Every firewall rule for PowerMax traces back to Dell's documentation for your versions
- Hosts discover the expected iSCSI targets

---

## See also

- [Dell PowerMax — Architecture](../how-it-works/)
- [Dell PowerMax — Operations](../../operations/)
- [Dell SRDF-A — Ports](../../srdf-a/architecture/ports.md)
- [Dell SRDF-S — Ports](../../srdf-s/architecture/ports.md)
