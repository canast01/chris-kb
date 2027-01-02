---
description: "Pure1 operations overview."
tags:
  - operations
  - pure

---
# Pure1 — Operations

<div class="kb-summary">
Day-to-day Pure1 work: review alerts and health, watch capacity and performance, check protection and security assessments, keep subscriptions and recommendations current, and answer common questions in the FAQ.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, SaaS (public REST API 1.x, documented through 1.7)*
</div>

## Before you begin

<!-- b1-p1 -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com), the Everpure Certified Pure1 Professional exam objectives, the official Pure1 REST API 1.7 specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)) and Everpure's Python client ([py-pure-client](https://github.com/PureStorage-OpenConnect/py-pure-client)). Pure1 Manage screens change often; check the in-product help for your view. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_d: "Daily: alerts"
n_w: "Weekly: capacity,\nprotection"
n_m: "Monthly: security,\nlifecycle"
n_d -> n_w
n_w -> n_m
```

## Routine

| When | Task | Page |
|---|---|---|
| Daily | Alerts and health | [Alerts](../alerts/index.md), [Array Health](../health/index.md) |
| Weekly | Capacity, performance, protection | [Capacity](../capacity/index.md), [Performance](../performance/index.md) |
| Monthly | Security assessment, anomalies, subscriptions | [Security](../security/index.md), [Lifecycle](../lifecycle/index.md) |

Questions: [FAQ](faq.md).

## Verify

- Each routine has an owner

---

## See also

- [Alerts](../alerts/)
- [Architecture](../architecture/)
- [Capacity](../capacity/)
- [Cli Reference](../cli-reference/)
- [Deploy](../deploy/)
- [Design Standards](../architecture/design-standards.md)
- [Health](../health/)
- [Integration](../architecture/integrations.md)
- [Learning Path](../learning-path/)
- [Lifecycle](../lifecycle/)
- [Performance](../performance/)
- [Scripts](../scripts/)
- [Security](../security/)
- [Support](../support/)
- [Troubleshooting](../troubleshooting/)
- [Vendor Support](../vendor-support/)
- [Pure1 — Overview](../)
