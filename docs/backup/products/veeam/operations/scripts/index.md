---
tags:
  - operations
  - veeam
description: "PowerShell scripts for Veeam job management, capacity reporting, SLA health checks, and backup copy automation."
---
# Veeam — Scripts

<div class="kb-summary">
PowerShell scripts for Veeam job management, capacity reporting, SLA health checks, and backup copy automation.

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*
</div>

- Store VBR credentials using Windows Credential Manager or retrieve from CyberArk at runtime.
- Use `Try/Catch/Finally` blocks to ensure `Disconnect-VBRServer` is called even on error.

```d2
direction: down

verify: "Verify" {shape: rectangle}

```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** test a restore on a separate, isolated system that can't reach live systems. Never restore over the original as a test. This is a general safety rule
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Veeam — Procedures](../procedures/)
- [Veeam — CLI Reference](../cli-reference/)
- [Veeam — Health Checks](../health-checks/)
