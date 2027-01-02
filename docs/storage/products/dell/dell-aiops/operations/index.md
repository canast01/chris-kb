---
tags:
  - dell
  - operations
description: "Dell AIOps operations: daily checklist, alert and health issue triage, and health score decline."
---
# Dell AIOps Operations

<div class="kb-summary">
What to look at every day, and what to do when a health score drops. The detailed steps are in [Health Checks](health-checks.md) and [Procedures](procedures.md).

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
direction: down
s: "Start: the lowest health score"
c: "Gray score?" {shape: diamond}
n: "Fix the connection first"
w: "Open the issue with most impact"
r: "Read the recommended remediation"
f: "Fix it on the system, in a change"
v: "Check after the next upload"
s -> c
c -> n: "yes"
c -> w: "no"
w -> r -> f -> v
```

## Before you begin

- **Access:** a Dell AIOps account with the Admin or Standard role
- **Timing:** reviewing Dell AIOps changes nothing; fixes on the systems themselves follow your change process

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691.13, September 2026).

---

## Daily checklist

This is the short version. [Health Checks](health-checks.md) has the full routine, and the checks before and after a change.

| Check | Where | Pass |
|---|---|---|
| Health scores | **Monitor > Infrastructure** (Health view) | No system Poor (0 to 70); Fair (71 to 94) systems have an owner |
| Missing systems | Same view, against **your own list** | Every system is there, with a recent Last Contact Time |
| Connectivity | Same view; **Connectivity** page | No gray scores (connectivity problem) |
| New health issues | **Monitor > Health Issues** | Each new issue has a ticket |
| Capacity | **Capacity Approaching Full** tile on the Home page | Nothing Imminent or Full without a plan |
| Performance impacts | Home page; **Monitor > Infrastructure** (Performance view) | Each impact explained or ticketed |
| Collectors | **Collectors** section (Admin menu) | All collectors healthy |
| Webhooks | **Integrations** page | No failed deliveries |

## Alert and health issue triage

1. Start with the systems with the lowest health score. The score is 100 minus the worst single issue, so fixing that
   issue raises it most.
2. Open the issue's details and read the **recommended remediation**.
3. Alerts come from the system: acknowledge and clear them **on the system itself**, not in Dell AIOps.
4. Raise a change for any fix on the system, or open a Dell service request. Open requests are listed on the
   **Service Requests** page.
5. After the fix, check that the issue is gone after the system's next upload.

## Health score decline

1. Open the system under **Monitor > Infrastructure** and look at its five categories: Components, Configuration,
   Capacity, Performance, Data Protection. A negative number shows the deduction for the worst issue in that category.
2. Read the issue with the biggest deduction first.
3. For capacity, check the system's capacity forecast; for performance, check its performance charts for anomalies
   and impacts.

---

## See also

- [Health Checks](health-checks.md)
- [Procedures](procedures.md)
- [FAQ](faq.md)
- [Alerts](../alerts/index.md)
- [Architecture](../architecture/index.md)
- [Cli Reference](../cli-reference/index.md)
- [Deploy](../deploy/index.md)
- [Design Standards](../architecture/design-standards.md)
- [Insights](../insights/index.md)
- [Integration](../architecture/integrations.md)
- [Learning Path](../learning-path/index.md)
- [Lifecycle](../lifecycle/index.md)
- [Recommendations](../recommendations/index.md)
- [Reporting](../reporting/index.md)
- [Scripts](../scripts/index.md)
- [Security](../security/index.md)
- [Troubleshooting](../troubleshooting/index.md)
- [Vendor Support](../vendor-support/index.md)
- [Dell AIOps — Overview](../index.md)
