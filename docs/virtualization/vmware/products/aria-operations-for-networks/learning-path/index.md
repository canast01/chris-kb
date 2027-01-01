---
description: "Aria Operations for Networks 6.14 learning path: reading order through these pages."
tags:
  - aria-networks
  - learning-path
  - vmware

---
# Aria Operations for Networks — Learning Path

<div class="kb-summary">
Recommended reading order for Aria Operations for Networks 6.14: architecture and sizing, deployment, the CLI and API, backups and upgrades, security, then troubleshooting.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Reading Order

<!-- b1-aon -->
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

1. [How It Works](../architecture/how-it-works.md) and [Design Standards](../architecture/design-standards.md).
2. [Deploy](../deploy/index.md).
3. [CLI Reference](../operations/cli-reference.md), [Scripts](../operations/scripts.md),
   [Backup and Restore](../operations/backup-restore.md), [Install and Upgrade](../operations/install-upgrade.md).
4. [Security](../security/index.md).
5. [Troubleshooting](../troubleshooting/index.md).

Broadcom's [6.14 documentation](https://techdocs.broadcom.com/us/en/vmware-cis/aria/aria-operations-for-networks/6-14.html)
is free on TechDocs.

---

## See also

- [Aria for Networks — Deploy](../deploy/)
- [Aria for Networks — Procedures](../operations/procedures/)
- [Aria for Networks — Common Issues](../troubleshooting/common-issues/)
