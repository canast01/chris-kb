---
description: "VxRail 8.0.x learning path: reading order through these pages."
tags:
  - learning-path
  - vxrail

---
# VxRail — Learning Path

<div class="kb-summary">
Recommended reading order for VxRail 8.0.x: cluster types and components, deployment, LCM upgrades, backups and log bundles, security, then troubleshooting and Dell support.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Reading Order

<!-- b1-vx -->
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
3. [Install and Upgrade](../operations/install-upgrade.md), [Backup and Restore](../operations/backup-restore.md),
   [CLI Reference](../operations/cli-reference.md), [Scripts](../operations/scripts.md).
4. [Security](../security/index.md).
5. [Troubleshooting](../troubleshooting/index.md) and [Vendor Support](../vendor-support/index.md).

Dell's VxRail guides are on [Dell Support](https://www.dell.com/support); step-by-step procedures are in SolVe Online.

---

## See also

- [VxRail — Deploy](../deploy/)
- [VxRail — Procedures](../operations/procedures/)
- [VxRail — Common Issues](../troubleshooting/common-issues/)
