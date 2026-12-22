---
tags:
  - dr
description: "Service level objectives: the difference between SLI, SLO and SLA, how to choose targets, error budgets, and alerts based on burn rate with the right numbers."
---
# Service Level Objectives (SLO)

<div class="kb-summary">
An SLO is a target for how well a service works for its users. It helps you decide when to change things and when to work on reliability instead.
</div>

---

## Three terms

| Term | Meaning | Example |
|---|---|---|
| **SLI**, indicator | What you measure | Share of requests that succeed |
| **SLO**, objective | Your own target | 99.9% over 30 days |
| **SLA**, agreement | A contract, with consequences | 99.5%, or the customer gets money back |

Keep the SLO stricter than the SLA, so you notice problems before the contract does.

---

## Choose a target

1. Choose what users care about: does it work, is it fast, is the data right?
2. Measure it for a few weeks before you set a target.
3. Set the target where users are still happy. **100% is the wrong target**: it's very expensive, and it forbids every change.
4. Agree what happens when you miss it.

**Examples to start from.** Use your own measurements:

| Service | Indicator | Example target |
|---|---|---|
| Web application | Requests that succeed | 99.9% |
| Web application | Requests answered within 500 ms | 95% |
| DNS | Queries answered | 99.99% |
| Storage | Reads and writes within 5 ms | 99% |
| Backup | Systems with a good backup from the last 24 hours | 99% |

Two to four targets for each service are enough. For response times, use "share of requests faster than X", not an average. An average hides the slow ones.

---

## Error budget

The error budget is what the target allows to go wrong: **100% − SLO**.

With 99.9% over 30 days, the budget is 0.1%. That's 43 minutes of full outage, or 1,000 failed requests out of a million.

- **Budget left:** go on with changes and tests.
- **Budget used up:** stop risky changes, and work on reliability until it recovers.

---

## Alerts: how fast is the budget going?

The **burn rate** is the error rate divided by the allowed error rate. At burn rate 1, the budget lasts exactly for the whole period.

| Burn rate | A 30-day budget is gone in | Error rate at 99.9% |
|---|---|---|
| 1 | 30 days | 0.1% |
| 3 | 10 days | 0.3% |
| 6 | 5 days | 0.6% |
| 14.4 | 50 hours | 1.44% |
| 1,000 | 43 minutes | 100%, a full outage |

Google's recommended start for a 99.9% target:

| Action | Burn rate | Long window | Short window | Budget used by then |
|---|---|---|---|---|
| Wake someone | 14.4 | 1 hour | 5 minutes | 2% |
| Wake someone | 6 | 6 hours | 30 minutes | 5% |
| Open a ticket | 1 | 3 days | 6 hours | 10% |

```d2
direction: right

l: "Long window\nabove the burn rate?" {shape: diamond}
s: "Short window\nabove it too?" {shape: diamond}
a: "Alert"
n: "No alert\nit was short, or it's over"

l -> s: "Yes"
s -> a: "Yes"
l -> n: "No"
s -> n: "No"
```

**Both** windows must be over the limit. The long one ignores short spikes, and the short one ends the alert soon after the problem is fixed.

```yaml
# Prometheus rule for a 99.9% target. The two job:... series are your own recording rules
- alert: ErrorBudgetFastBurn
  expr: |
    job:slo_errors_per_request:ratio_rate1h{job="myjob"} > (14.4 * 0.001)
    and
    job:slo_errors_per_request:ratio_rate5m{job="myjob"} > (14.4 * 0.001)
  labels:
    severity: page
```

Services with few requests need another way: one failed request out of ten already looks like a disaster.

---

## Review

| When | Look at |
|---|---|
| Each month | Result, budget left, what used it |
| Each quarter | Is the target still right? Do users agree? |
| After a serious outage | Did the alert come in time? |

---

## Sources

- Google SRE workbook: [Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/) and [Implementing SLOs](https://sre.google/workbook/implementing-slos/)

## See also

- [Service Availability](../service-availability/index.md)
- [Reliability Engineering](../reliability-engineering/index.md)
