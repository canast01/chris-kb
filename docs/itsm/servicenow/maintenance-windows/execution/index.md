---
tags:
  - servicenow
  - maintenance-windows
  - change-management
description: "Carry out a maintenance window: roles, the rhythm for each step, time checkpoints, silence monitoring with an end time, and what to do with surprises."
---
# Maintenance Window Execution

<div class="kb-summary">
Follow the plan, watch the clock, and stop when something is different from what you expected.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

The commands and a log to copy are under [Deployment Procedure](../../change-management/deployment-procedure/index.md). This page is about how to lead the evening.

```d2
direction: down

r: "Read the step aloud"
d: "Do it"
c: "As expected?"
w: "Write down the time"
s: "Stop and think"
b: "Go back"

r -> d -> c
c -> w: "yes"
w -> r: "next step"
c -> s: "no"
s -> r: "explained"
s -> b: "not explained,\nor time is up"
```

## Roles

| Role | Task |
|---|---|
| **Leads** | Has plan and clock, decides, informs |
| **Does it** | Types |
| **Reads along** | Looks at each command before Enter, writes the log |
| **Tests** | Department or application team |

Alone at night? Then only small things with a simple way back. For everything else, at least two.

## Start

1. Go or no-go: [Pre-Maintenance Checks](../pre-checks/index.md).
2. Change to **Implement**.
3. Silence monitoring, **only for the affected systems and with an end time**. Forgotten silence is one of the most frequent causes of failures nobody notices.
4. Send the start message.

## Watch the clock

Example with 3 hours, 22:00 to 1:00, way back 45 minutes:

| Time | Question |
|---|---|
| 22:45 | Are we where we should be? |
| 23:30 | Will we finish the rest? If not, what can be left out? |
| **23:45** | **Decision: it works, or we go back** |
| 0:30 | Way back finished, tests |
| 1:00 | End |

If you'd like more time: ask the owner of the service **before** the time is up, not after.

## Something is different

1. **Stop.** Don't try the next command quickly.
2. Say aloud what you expected and what you see.
3. Can you explain it? Then write it down and go on.
4. If not: 10 minutes to search, then decide.
5. If you find something else that's broken: note it, don't repair it now.

Never enter commands from the internet at 11 p.m. on a production server that you don't understand.

## When it's really broken

- The incident begins: open one, lead it as an [incident](../../incident-management/escalation/index.md).
- Call the vendor early. The way back can go on at the same time.
- Relieve people after several hours. Tired people make it worse.

## Finish

Go on with [Closeout](../closeout/index.md). Only when that's done is the window over.

## Sources

- [Process a change request](https://www.servicenow.com/docs/r/it-service-management/change-management/t_ProcessAChangeRequest.html)

## See also

- [Backout Plan](../../change-management/backout-plan/index.md)
- [Maintenance Window Communications](../communications/index.md)
