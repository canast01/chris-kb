---
description: "VCF 9.0 operations: VCF Operations console, upgrades, backups, passwords and sos, from Broadcom's documentation."
tags:
  - operations
  - vcf
  - vmware

---
# VCF — Operations

<div class="kb-summary">
Running VMware Cloud Foundation 9.0 day to day: most tasks move into VCF Operations (passwords, SDDC Manager settings, backups, licences), upgrades follow a fixed order, and the sos tool on SDDC Manager runs health checks and collects logs.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Before you begin

<!-- b1-vcf -->
Facts come from Broadcom's **VMware Cloud Foundation 9.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    A["VCF Operations<br/>console"] --> B["Passwords,<br/>backups"] --> C["Upgrades in order"] --> D["sos health<br/>checks"]
```

## Pages

- [Health Checks](health-checks.md), [Procedures](procedures.md), [Backup and Restore](backup-restore.md)
- [Install and Upgrade](install-upgrade.md), [CLI Reference](cli-reference.md), [Scripts](scripts.md), [FAQ](faq.md)
