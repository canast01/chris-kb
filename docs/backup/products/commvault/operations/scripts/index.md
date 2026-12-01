---
tags:
  - commvault
  - operations
description: "PowerShell and qscript automation for Commvault job management, SLA reporting, client health checks, and storage utilisation."
---
# Commvault — Scripts

<div class="kb-summary">
PowerShell and qscript automation for Commvault job management, SLA reporting, client health checks, and storage utilisation.

*Applies to: Commvault 11.44 LTS / 11.46 Innovation*
</div>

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

- [Commvault — Procedures](../procedures/)
- [Commvault — CLI Reference](../cli-reference/)
- [Commvault — Health Checks](../health-checks/)
