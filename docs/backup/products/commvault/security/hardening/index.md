---
tags:
  - commvault
  - security
description: "Hardening reference covering Network Security, Security Hardening Checklist."
---
# Commvault — Hardening

<div class="kb-summary">
Hardening reference covering Network Security, Security Hardening Checklist.

*Applies to: Commvault 11.44 LTS / 11.46 Innovation*
</div>

```d2
direction: down

network_security: "Network Security" {shape: rectangle}
security_hardening_checklist: "Security Hardening Checklist" {shape: rectangle}

network_security -> security_hardening_checklist: hardens
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Network Security

| Port | Purpose | Restriction |
|---|---|---|
| 8400/TCP | Default CVD port (GxCVD) on all Commvault machines | Allow only between Commvault components |
| 8401/TCP | CommServe Server Event Manager — CommCell Console | Restrict to admin subnets |
| 8403/TCP | Tunnel port (GxFWD) — all data and control traffic through firewalls | Allow only between Commvault components, bidirectionally |
| 80, 443/TCP | Command Center web UI | Restrict to admin subnets |

Source: [Required Ports and Use Case-Specific Ports](https://documentation.commvault.com/v11/commcell-console/port_requirements_for_commvault.html).

## Security Hardening Checklist

- [ ] RBAC configured — all users assigned to roles via AD groups
- [ ] No shared admin credentials
- [ ] Encryption enabled for all regulated data policies
- [ ] DDB encryption enabled
- [ ] 2FA enabled for Command Center
- [ ] Commvault ports (8400, 8401, 8403) firewall-restricted to Commvault components and admin subnets
- [ ] CyberArk integration active for service account passwords
- [ ] Audit log forwarded to SIEM; alerts configured
- [ ] CommServe OS and SQL Server on supported, patched versions

---

## See also

- [Commvault — Authentication](../authentication/)
- [Commvault — Access Control](../access-control/)
- [Commvault — Encryption](../encryption/)
