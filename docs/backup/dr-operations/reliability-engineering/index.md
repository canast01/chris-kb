---
tags:
  - dr
description: "Reliability engineering for infrastructure: error budgets, removing single points of failure, reviews after incidents, and less manual work."
---
# Reliability Engineering

<div class="kb-summary">
Make failures rarer, smaller and shorter. The ideas come from Google's site reliability engineering (SRE), and most of them work for normal infrastructure teams too.
</div>

---

## How it fits together

```d2
direction: right

slo: "Set a target\nfor the service"
m: "Measure what\nusers get"
q: "Better than\nthe target?" {shape: diamond}
c: "Go on with changes"
f: "Work on reliability first"

slo -> m -> q
q -> c: "Yes"
q -> f: "No"
c -> m
f -> m
```

See [Service Level Objectives](../service-level-objectives/index.md) for targets and error budgets.

---

## Find single points of failure

Walk through a service from the user to the disk. For each part, ask: **what happens if this stops now?**

| Often missed | Check |
|---|---|
| Both cluster nodes in one rack, or on one power feed | Separate them |
| Two network cards, one switch | Use two switches |
| DNS, time or sign-in on the platform that needs them | Keep one server elsewhere |
| A certificate or password that expires everywhere at once | Monitor the dates |
| One person who knows how it works | Write it down, and let someone else do it once |

Two copies only help if they fail independently, and if someone has tested the switch between them.

---

## Review after an incident

Do it within a few days, for every serious incident. Write down:

1. What users noticed, and for how long
2. The timeline: started, noticed, understood, fixed
3. Why it happened, and why it wasn't noticed earlier
4. What helped, and what slowed you down
5. Actions, each with an owner and a date

**No blame.** People acted on what they knew at that moment. If a single mistake can stop a service, change the system.

---

## Less manual work

Google calls it **toil**: manual, repeated work that grows with the number of systems and leaves nothing lasting. Google's teams aim to spend less than half of their time on it.

| Toil | Instead |
|---|---|
| Renew certificates by hand | Automatic renewal, plus an alert for the date |
| Check each backup by hand | Report only failures and **missing** jobs |
| Sign in to servers to check their health | Monitoring with a few useful alerts |
| Delete old VM snapshots | A report with owners. Never delete them automatically without a check |
| Build servers by hand | Templates and Ansible |

Automate the safe, frequent tasks first. Automation also makes mistakes faster, so test it, limit it to a few systems at a time, and log what it does.

---

## Checklist

- [ ] Important services have a target, and someone looks at it every month
- [ ] Serious incidents have a review, and its actions get done
- [ ] Known single points of failure are listed, with an owner or an accepted risk
- [ ] [Failure tests](../failure-testing/index.md) and [recovery tests](../recovery-testing/index.md) are planned
- [ ] Every alert needs an action. Others are removed

---

## Sources

- Google SRE books: [Eliminating toil](https://sre.google/sre-book/eliminating-toil/), [Postmortem culture](https://sre.google/sre-book/postmortem-culture/) and [Implementing SLOs](https://sre.google/workbook/implementing-slos/)

## See also

- [Service Availability](../service-availability/index.md)
- [Health Checks](../health-checks/index.md)
