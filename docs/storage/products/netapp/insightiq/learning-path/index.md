---
description: "Dell InsightIQ learning path: reading order through architecture, deployment, operations, security and troubleshooting pages."
tags:
  - learning-path
  - dell
---
# Dell InsightIQ — Learning Path

<div class="kb-summary">
Recommended reading order for Dell InsightIQ 6.4: architecture and sizing, deployment, operations, security and troubleshooting.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Reading Order

<!-- b1-iiq -->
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

1. [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md),
   [Ports](../architecture/ports.md) and [Capacity](../capacity/index.md).
2. [Deploy](../deploy/index.md) and [Lifecycle](../lifecycle/index.md).
3. [Operations](../operations/index.md), [Scripts](../scripts/index.md) and [FAQ](../operations/faq.md).
4. [Security](../security/index.md) and [Integration](../architecture/integrations.md).
5. [Troubleshooting](../troubleshooting/index.md), [Known Issues](../troubleshooting/known-issues.md) and
   [Vendor Support](../vendor-support/index.md).

---

## See also

- [Insightiq — Deploy](../../deploy/)
