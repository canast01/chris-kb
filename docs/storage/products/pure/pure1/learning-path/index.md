---
description: "Pure1 learning path mapped to the P1P exam domains."
tags:
  - learning-path
  - pure

---
# Pure1 — Learning Path

<div class="kb-summary">
A study path to the Everpure Certified Pure1 Professional (P1P) exam: unified observability 30%, storage and subscription lifecycles 30%, securing and protecting storage 20%, IT automation 20%.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, SaaS (public REST API 1.x, documented through 1.7)*
</div>

## Overview

<!-- b1-p1 -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com), the Everpure Certified Pure1 Professional exam objectives, the official Pure1 REST API 1.7 specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)) and Everpure's Python client ([py-pure-client](https://github.com/PureStorage-OpenConnect/py-pure-client)). Pure1 Manage screens change often; check the in-product help for your view. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_o: "Observability 30%"
n_l: "Lifecycles 30%"
n_s: "Security 20%"
n_a: "Automation 20%"
n_o -> n_l
n_l -> n_s
n_s -> n_a
```

## P1P Exam

Multiple choice, online proctored, closed book, US$300, valid 3 years. Everpure's study guide
doesn't publish the question count, duration or pass mark.

| Domain | Weight | Topics |
|---|---|---|
| Mastering unified observability | 30% | Fusion fleet and Topology View, alerts and health, capacity and performance, AI Copilot, mobile app, API, reporting |
| Storage and subscription lifecycles | 30% | Appliance and subscription genealogy, subscriptions, recommendations, Planning page, orders, self-service upgrades |
| Securing and protecting | 20% | Everpure IAM, security and data protection assessments, anomaly detection, Protection pages, Log Center and SIEM |
| IT automation | 20% | AI Copilot, Workflow Orchestration, Pure1 Manage MCP |

Study pages: [How It Works](../architecture/how-it-works.md), [Alerts](../alerts/index.md),
[Capacity](../capacity/index.md), [Lifecycle](../lifecycle/index.md), [Security](../security/index.md),
[Scripts](../scripts/index.md).

---

## See also

- [Pure1 — Deploy](../../deploy/)
