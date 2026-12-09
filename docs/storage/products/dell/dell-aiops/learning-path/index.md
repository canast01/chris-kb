---
tags:
  - dell
  - learning-path
description: "Recommended reading order for Dell AIOps. Follow these stages in order to build a complete mental model before working with it in production."
---
# Dell AIOps (APEX AIOps) — Learning Path

<div class="kb-summary">
Recommended reading order for Dell AIOps. Follow these stages in order to build a complete mental model before working with it in production.

*Applies to: Dell AIOps*
</div>

```d2
direction: right

architecture: "Architecture: data flow, health score" {shape: rectangle}
deployment: "Deployment: connect systems, roles, notifications" {shape: rectangle}
operations: "Operations: daily checks, health issues" {shape: rectangle}
security: "Security: roles, SSO, Collector" {shape: rectangle}
troubleshooting: "Troubleshooting: connectivity, emails, webhooks" {shape: rectangle}

architecture -> deployment -> operations -> security -> troubleshooting
```

## Stage 1 — Architecture

**Goal**: Understand how Dell systems send data to Dell AIOps and what it does with it.

**Read in this order**:

- [How It Works](../architecture/how-it-works/) — secure connect gateway and the Collector, the health score, anomaly and capacity analytics.
- [Design Standards](../architecture/design-standards/) — prerequisites (ProSupport contract, connectivity, roles) and the operating model.
- [Integrations](../architecture/integrations/) — webhooks, per-user email and the read-only REST API.

**Why first**: Dell AIOps is the new name of CloudIQ: one product, not two layers. Knowing where data comes from
explains most problems.

---

## Stage 2 — Deployment

**Read**:

- [Deploy](../deploy/) — connecting systems, the Collector, roles, notifications and webhooks.
- [Lifecycle](../lifecycle/) — what Dell updates, what you update (Collector, API credentials), decommissioning.

---

## Stage 3 — Operations

**Read in this order**:

- [Operations](../operations/) — the daily checklist and health issue triage.
- [Alerts](../alerts/) — alerts (acknowledged on the system), health issues and the health score.
- [Insights](../insights/) — performance anomalies and impacts, capacity predictions.
- [Recommendations](../recommendations/) — recommended remediation and recommended updates.
- [Reporting](../reporting/) — custom reports and CSV exports.
- [CLI Reference](../cli-reference/) and [Scripts](../scripts/) — the read-only API and a tested health-check script.

---

## Stage 4 — Security

**Read**:

- [Security](../security/) — roles, single sign-on, the Audit Log, hosting and the Collector's security settings.

---

## Stage 5 — Troubleshooting

**Read**:

- [Troubleshooting](../troubleshooting/) — missing systems, gray scores, Collector problems, emails and webhooks.
- [Vendor Support](../vendor-support/) — what to collect and how to open a case.

**Why last**: Troubleshooting makes most sense once you know the normal operating state.

---

## See also

- [Dell Aiops — Deploy](../deploy/)
