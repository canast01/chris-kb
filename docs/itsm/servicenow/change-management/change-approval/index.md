---
tags:
  - servicenow
  - change-management
description: "Change approval: who approves at which risk, what approvers should check, CAB meeting, emergency approval, freeze periods and frequent reasons for rejection."
---
# Change Approval Process

<div class="kb-summary">
Small changes need little approval, risky ones a lot. This page says who decides, and what they should look at.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: down

q: "Which type?"
s: "Standard:\nalready approved"
n: "Normal:\nrisk?"
e: "Emergency:\n2 people, at once"
l: "Low:\nteam lead"
m: "Medium:\nCAB"
h: "High:\nCAB and owner\nof the service"

q -> s
q -> n
q -> e
n -> l
n -> m
n -> h
```

## Who approves?

An example to adapt. How risk is measured: [Risk Assessment](../risk/index.md).

| Type | Risk | Approval by | Hand in |
|---|---|---|---|
| Standard | Always low | Nobody: the template is approved | Any time |
| Normal | Low | Team lead | 2 working days before |
| Normal | Medium | CAB | 5 working days before |
| Normal | High | CAB, owner of the service, management | 10 working days before |
| Emergency | Any | Two people from a fixed list | At once |

In ServiceNow, this belongs in a *change approval policy*. As delivered, a normal change needs two levels: technical approval in *Assess*, then CAB in *Authorize*.

**Nobody approves their own change.** That also applies to managers.

## What approvers should look at

1. Do I understand what's going to happen? If not, ask. That's not embarrassing.
2. What's the worst that can happen, and who notices it?
3. Is the way back **tested**? Does it fit in the planned time?
4. Has it been done like this on a test system? What's different there?
5. Are the right people there, also from neighbor teams?
6. Is something else happening at the same time?

An approval without reading is worse than none, because everybody relies on it.

## Reasons for rejection

| Reason | What helps |
|---|---|
| No way back | Write it step by step, with duration |
| Not tested | Do it on a test system, attach the result |
| Conflict | Agree with the other team or choose another time |
| Devices are missing | Add all of them under **Affected CIs** |
| Nobody asked the owner | Get their consent in the change |

## CAB meeting

The CAB (*Change Advisory Board*) advises on larger changes, usually once a week.

- The list goes out one or two days before. The meeting isn't for reading.
- The person who does the change is there, or somebody who can answer questions.
- Also look back: what went wrong last week?
- **If hardly anything is ever discussed, the wrong changes are on the list.** Make standard changes out of them.

## Emergency

Fixed list of people, with deputies, for day and night. Two of them approve: one knows the technology, one the business. By phone is fine; name and time go into the change. The complete text follows within one working day. See [Emergency Change Procedure](../emergency-change/index.md).

## Freeze periods

For times such as the end of the financial year or a big sale:

- In ServiceNow, enter them as a **blackout schedule**. Then they show up as conflicts by themselves.
- Say exactly what's forbidden. *Nothing at all* is rarely right.
- **Urgent security updates remain possible.** Attackers like holidays.
- Plan the first days afterward. Otherwise everything happens at once.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Stuck in *Assess* | Assignment group has no members, or the person is away | Check **Approvers**, set up a deputy |
| Approver can't open the change | Only has `approval_user` | Details in the approval, or role `itil` |
| Approval is requested again | The change went back to *New* | Intended, after important changes to the plan |

## Sources

- [Change approval policy](https://www.servicenow.com/docs/r/it-service-management/change-management/change-approval-policy.html)
- [Change types](https://www.servicenow.com/docs/r/it-service-management/change-management/change-types.html)
- [CAB Workbench](https://www.servicenow.com/docs/r/it-service-management/change-management/cab-workbench.html)
- [Blackout and maintenance schedules](https://www.servicenow.com/docs/r/it-service-management/change-management/t_CreateBlkoutMaintSched.html)

## See also

- [Change Risk Assessment](../risk/index.md)
- [Maintenance Windows — Planning](../../maintenance-windows/planning/index.md)
