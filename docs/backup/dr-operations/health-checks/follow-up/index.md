---
tags:
  - dr
description: "Follow up health check findings: priorities, a good ticket, owners, accepting a risk, and when something is really finished."
---
# Follow-Up of Findings

<div class="kb-summary">
A finding only helps if somebody solves it. Give each one a priority, one named owner and a date, and check that the solution works.
</div>

---

## From finding to finished

```d2
direction: right

f: "Finding"
p: "Priority"
o: "Owner\nand date"
s: "Solve it, or\naccept the risk"
v: "Repeat the check"
c: "Close"

f -> p -> o -> s -> v -> c
v -> o: "still there"
```

---

## Priority

Examples. Use your own times:

| Priority | When | Start |
|---|---|---|
| **Critical** | Users are affected, or data could be lost now | At once, as an incident |
| **High** | It could become an outage in a day or two. **An important system has no backup** | Same day |
| **Medium** | It could become a problem within weeks | Within a week |
| **Low** | Tidying up | When it fits, or decide not to do it |

---

## A good ticket

> **Bad:** "Disk problem"
>
> **Good:** "db01: /var is 87% full and grows by 1% a day. Full in about two weeks"

- [ ] What, where, since when, and the value compared with the limit
- [ ] What happens if nobody does anything
- [ ] Evidence attached
- [ ] **One person** as the owner, not a team
- [ ] A date

No clear owner? The team lead decides on the same day. A finding without an owner stays open forever.

---

## Accept a risk

Sometimes a solution costs more than the problem. That's fine if it's a decision:

- The person who owns the **business** service signs, not the technician
- It says what can happen, and how likely it is
- It has an **end date**, one year at most, and then it's decided again

---

## Really finished

- [ ] The same check that found it is now fine
- [ ] The cause is solved, not only the symptom
- [ ] Other systems were checked for the same problem
- [ ] If people found it, monitoring would find it next time

Once a week, look at everything that's late. Once a quarter, look at what keeps coming back. Three tickets for the same thing are one problem.

## See also

- [Daily Checks](../daily-checks/index.md)
- [Reliability Engineering](../../reliability-engineering/index.md)
