---
tags:
  - dell
  - operations
description: "Dell AIOps operations: daily checklist, alert and health issue triage, and health score decline."
---
# Dell AIOps Operations

<div class="kb-summary">
Dell AIOps operations: daily checklist, alert and health issue triage, and health score decline.

*Applies to: Dell AIOps*
  <a class="kb-card" href="faq/"><strong>FAQ</strong><span>Frequently asked questions, common issues, and quick answers for day-to-day operations.</span></a>
</div>

```d2
direction: right

daily_checklist: "Daily checklist" {shape: rectangle}
alert_and_health_issue_triage: "Alert and health issue triage" {shape: rectangle}
health_score_decline: "Health score decline" {shape: rectangle}

daily_checklist -> alert_and_health_issue_triage
alert_and_health_issue_triage -> health_score_decline
```

## Before you begin

- **Access:** a Dell AIOps account with the Admin or Standard role
- **Timing:** reviewing Dell AIOps changes nothing; fixes on the systems themselves follow your change process

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691).

---

## Daily checklist

| Check | Where | Pass |
|---|---|---|
| Health scores | **Monitor > Infrastructure** (Health view) | No system Poor (0 to 70); Fair (71 to 94) systems have an owner |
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

- [Alerts](../alerts/)
- [Architecture](../architecture/)
- [Cli Reference](../cli-reference/)
- [Deploy](../deploy/)
- [Design Standards](../design-standards/)
- [Insights](../insights/)
- [Integration](../integration/)
- [Learning Path](../learning-path/)
- [Lifecycle](../lifecycle/)
- [Recommendations](../recommendations/)
- [Reporting](../reporting/)
- [Scripts](../scripts/)
- [Security](../security/)
- [Troubleshooting](../troubleshooting/)
- [Vendor Support](../vendor-support/)
- [Dell AIOps — Overview](../)
