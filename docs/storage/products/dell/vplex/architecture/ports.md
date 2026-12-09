---
tags:
  - vplex
  - dell
  - networking
  - firewall
  - ports
  - storage
  - federation
description: "Dell VPLEX ports: SSH 22 and SNMP agent UDP 161 from the GeoSynchrony 6.2 SP2 CLI guide; check Dell's VPLEX Security Configuration Guide for the full list."
---
# Dell VPLEX — Ports and Network Requirements

<div class="kb-summary">
Network ports for Dell VPLEX. Dell's GeoSynchrony 6.2 SP2 CLI guide confirms SSH on port 22 for the CLI and the SNMP agent on UDP port 161; the full port list (Unisphere, VPN between clusters, Cluster Witness, call-home) is in Dell's VPLEX Security Configuration Guide, which this page hasn't checked.

*Applies to: VPLEX GeoSynchrony 6.x*
</div>

![Dell VPLEX — Ports and Network Requirements](../../../../../assets/storage-dell-vplex-architecture-ports.svg)

## Before you begin

Only the ports marked **confirmed** come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2,
Rev. A00, April 2026). Get the full list from Dell's **VPLEX Security Configuration Guide** for your version before
you write firewall rules.

## Management

| Port | Protocol | Purpose | Source |
|---|---|---|---|
| 22 | TCP | SSH to the management server (VS2) or MMCS-A (VS6) for the CLI | **Confirmed** (CLI guide, "Logging in to the CLI") |
| 161 | UDP | SNMP agent on the management server | **Confirmed** (CLI guide, `snmp-agent status`) |
| HTTPS | TCP | Unisphere for VPLEX | Check the Security Configuration Guide |

## Not Confirmed Here

Check these in Dell's Security Configuration Guide and your design:

- The IPsec VPN between the two management servers in a Metro (`security ipsec-configure`, `vpn status`)
- Cluster Witness, which must sit in a third failure domain with its own power and network
- Call-home and System Reporting (SYR) to Dell
- NTP, SNMP traps and any syslog destinations
- iSCSI front-end ports, if your hardware and version use them

The data path (host to VPLEX, VPLEX to arrays, and between clusters) is Fibre Channel or IP depending on the model
and WAN type; `health-check` shows the WAN connectivity type.

## Verify

- From an administrator network, SSH to the management server works
- `vpn status` shows the VPN up (Metro)
- `notifications call-home test` succeeds
- `health-check --cluster_witness` shows Cluster Witness healthy (Metro)

---

## See also

- [Dell VPLEX — Architecture](../how-it-works/)
- [Dell VPLEX — Operations](../../operations/)
- [Dell RecoverPoint — Ports](../../recoverpoint/architecture/ports.md)
