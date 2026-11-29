---
tags:
  - security
  - veeam
description: "Hardening reference covering Network Security, Security Hardening Checklist."
---
# Veeam — Hardening

<div class="kb-summary">
Hardening reference covering Network Security, Security Hardening Checklist.

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*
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
| 443/TCP (v13) · 9392, 9420/TCP (v12) | VBR console / Web UI to backup server | Restrict to admin management subnets |
| 6162, 2500–3300/TCP | Veeam Data Mover (2500–3300 is failover) | Open between backup infrastructure components only |
| 443/TCP | vCenter API | VBR to vCenter |
| 6160/TCP | Veeam Installer Service | Between VBR server and managed components |

## Security Hardening Checklist

- [ ] RBAC configured with AD groups — no shared admin logins
- [ ] Encryption enabled on all jobs writing to cloud or off-site targets
- [ ] Linux hardened repository deployed for immutable local backups
- [ ] S3 Object Lock in Compliance mode for cloud capacity tier
- [ ] Encryption keys exported and stored in CyberArk/offline vault
- [ ] Backup server console/Web UI port (443 in v13; 9392 in v12) restricted to admin subnets via firewall
- [ ] CyberArk integration active for infrastructure credentials
- [ ] Audit log forwarded to SIEM; alerts configured
- [ ] Veeam ONE alert for any backup job failing > 2 consecutive times

---

## See also

- [Veeam — Authentication](../authentication/)
- [Veeam — Access Control](../access-control/)
- [Veeam — Encryption](../encryption/)
