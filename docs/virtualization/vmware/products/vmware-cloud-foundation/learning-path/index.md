---
description: "VCF 9.0 learning path: reading order through architecture, deployment, operations, security and troubleshooting pages."
tags:
  - learning-path
  - vcf
  - vmware

---
# VCF — Learning Path

<div class="kb-summary">
Recommended reading order for VMware Cloud Foundation 9.0: constructs and components, deployment with the VCF Installer, upgrades and backups, passwords and certificates, and troubleshooting with sos.

*Applies to: VMware Cloud Foundation 9.0 (9.0.x documentation, through 9.0.2.0)*
</div>

## Reading Order

<!-- b1-vcf -->
```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Architecture"
n_d: "Deploy"
n_o: "Operations"
n_s: "Security"
n_t: "Troubleshoot"
n_a -> n_d
n_d -> n_o
n_o -> n_s
n_s -> n_t
```

1. [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md) and
   [Integrations](../architecture/integrations.md) (the VCF 5.x to 9.0 map).
2. [Deploy](../deploy/index.md).
3. [Install and Upgrade](../operations/install-upgrade.md), [Backup and Restore](../operations/backup-restore.md),
   [Procedures](../operations/procedures.md) and [CLI Reference](../operations/cli-reference.md).
4. [Security](../security/index.md).
5. [Troubleshooting](../troubleshooting/index.md).

Broadcom's [VCF 9.0 documentation](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0.html) is
free on TechDocs.

---

## See also

- [VCF — Deploy](../deploy/)
- [VCF — Procedures](../operations/procedures/)
- [VCF — Common Issues](../troubleshooting/common-issues/)
