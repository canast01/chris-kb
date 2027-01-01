---
description: "Aria Operations dashboard standards: cloning predefined content, purpose, views, naming, sharing and export, based on Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware

---
# Aria Operations — Dashboard Standards

<div class="kb-summary">
Standards for building VMware Aria Operations dashboards: clone instead of editing predefined dashboards, one purpose per dashboard, reusable views, clear names, sharing through groups and exporting for backup.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. The standards below are good practice built on what the guide says; the one hard rule is that upgrades
overwrite edits to predefined content.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Clone, don't edit\npredefined"
n_b: "One purpose"
n_c: "Reuse views"
n_d: "Share by group"
n_e: "Export"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Standards

1. **Clone** predefined dashboards and views before changing them.
2. Give each dashboard **one audience and purpose**, and say so in its name.
3. Build **views** once and reuse them in widgets, reports and dashboards.
4. Share with **user groups**, not individuals.
5. **Export** important custom dashboards (UI or `ops-cli dashboard export`) before upgrades.

## Verify

- Custom dashboards are clones with clear names, shared by group, and have exports

---

## See also

- [Aria Operations — Procedures](../procedures/)
- [Aria Operations — Health Checks](../health-checks/)
- [Aria Operations — Common Issues](../../troubleshooting/common-issues/)
