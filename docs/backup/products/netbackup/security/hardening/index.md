---
tags:
  - netbackup
  - security
description: "Hardening reference covering NetBackup Security Architecture, Firewall Ports."
---
# NetBackup — Hardening

<div class="kb-summary">
Hardening reference covering NetBackup Security Architecture, Firewall Ports.

*Applies to: NetBackup 11.x*
</div>

```d2
direction: down

netbackup_security_architecture: "NetBackup Security Architecture" {shape: rectangle}
firewall_ports: "Firewall Ports" {shape: rectangle}

netbackup_security_architecture -> firewall_ports: hardens
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## NetBackup Security Architecture

Forward to SIEM: export NetBackup audit records (for example with `nbauditreport`) and ship them with your log forwarder. See the [Security and Encryption Guide](https://docs.cohesity.com/docs/netbackup/11.2.0.1/21733320-173772184-0).

## Firewall Ports

| Source | Destination | Port | Purpose |
|---|---|---|---|
| Primary | Media, Clients | 1556 (13724 with Resilient Network) | PBX (vnetd) |
| Clients | Primary | 1556 (13724 with Resilient Network) | PBX (vnetd) |
| OpsCenter | Master | 1556 | Reporting |
| Admin workstation | Primary (web UI / API) | 443 | NBWMC |
| Java console host | Primary | 1556, 13724 | PBX, vnetd |

---

## See also

- [Netbackup — Authentication](../authentication/)
- [Netbackup — Access Control](../access-control/)
- [Netbackup — Encryption](../encryption/)
