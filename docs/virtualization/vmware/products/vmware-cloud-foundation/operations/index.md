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

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "VCF Operations\nconsole"
n_b: "Passwords,\nbackups"
n_c: "Upgrades in order"
n_d: "sos health\nchecks"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Pages

- [Health Checks](health-checks.md), [Procedures](procedures.md), [Backup and Restore](backup-restore.md)
- [Install and Upgrade](install-upgrade.md), [CLI Reference](cli-reference.md), [Scripts](scripts.md), [FAQ](faq.md)
