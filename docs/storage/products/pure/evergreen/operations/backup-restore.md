---
description: "Evergreen and data protection: pointers."
tags:
  - operations
  - pure

---
# Evergreen — Backup and Restore

<div class="kb-summary">
Evergreen doesn't change data protection: snapshots, replication and SafeMode are array features covered on the FlashArray and FlashBlade pages. Ever Modern upgrades are designed to need no data migration.

*Applies to: Everpure (formerly Pure Storage) Evergreen//Forever, Evergreen//Foundation and Evergreen//Flex subscriptions (program terms as published in 2026)*
</div>

## Before you begin

<!-- b1-eg -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen pages: the [Evergreen Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), the [Evergreen//Forever subscription page](https://www.everpuredata.com/products/evergreen-staas/forever/subscriptions.html), Everpure's Evergreen//Flex FAQ, and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_e: "Evergreen"
n_a: "Array protection\nfeatures"
n_e -> n_a
```

## Where to Go

| Need | Page |
|---|---|
| FlashArray protection | [FlashArray Backup and Restore](../../flasharray/operations/backup-restore.md) |
| FlashBlade protection | [FlashBlade Backup and Restore](../../flashblade/operations/backup-restore.md) |

Take a fresh snapshot or confirm replication is current before an Ever Modern upgrade, as for any
maintenance.

---

## See also

- [Evergreen — Procedures](../procedures/)
- [Evergreen — Health Checks](../health-checks/)
