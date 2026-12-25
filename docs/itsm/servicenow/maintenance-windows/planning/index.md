---
tags:
  - servicenow
  - maintenance-windows
  - change-management
description: "Plan a maintenance window: choose the time, calculate the length with way back and reserve, regular windows, dependencies, and schedules in ServiceNow."
---
# Maintenance Window Planning

<div class="kb-summary">
When does it hurt least, and how long does it really take? With a calculation and the settings in ServiceNow.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

t: "Prepare\n15 min"
w: "Work\n60 min"
c: "Test\n20 min"
d: "Decide"
b: "Way back\n45 min"
r: "Reserve\n30 min"

t -> w -> c -> d -> b -> r
```

## How long?

```text
Prepare, go or no-go         15
Work, measured on test       60
Test                         20
Way back, measured           45     <- must always fit in
Reserve                      30
                            ---
Window                      170 minutes, so announce 3 hours
```

Nobody complains if you finish early. If you don't know the time: ask those who did it last time, and look at the real times in the old change.

## When?

| Check | Why |
|---|---|
| When is it really quiet? Look at monitoring, not at the clock | Night in Europe is daytime in Asia |
| Which jobs run at night? | Backup, billing, imports |
| End of month, quarter, year? | Accounting |
| Vendor and department reachable? | Sunday 3 a.m. is rarely good for questions |
| Not directly before a weekend or holiday | Unless it takes that long and people are on duty |
| Daylight saving time | In that night, an hour is missing or comes twice |
| Is the team rested? | After midnight, errors increase |

**With two nodes, you often don't need the night at all.** Tuesday morning with everybody there can be safer than Saturday night alone.

## Regular windows

Agree on fixed times, for example each third Sunday from 8 to 12. Advantages: no discussion each time, users know it, and updates really get installed. Different groups at different times: test first, production one week later, and never both nodes at once.

## What depends on it?

- [ ] Relationships in the CMDB viewed, in both directions
- [ ] Owners of the dependent services asked
- [ ] Shared things checked: network, sign-in, DNS, storage, load balancer
- [ ] No other change at the same time on the way back or the backup
- [ ] Interfaces to other companies informed

## In ServiceNow

1. **Change** → **Schedules** → **Maintenance Schedules** → **New**. For forbidden times: **Blackout Schedules**. Role: `itil_admin`.
2. Name, **time zone** and source. *Floating* means: the time zone of the person who's looking.
3. Under schedule entries: day, time, repetition.
4. Set the **condition** so that it only fits the right devices.
5. Test: create a change outside the time. Conflict detection must show it.

For a few devices, a normal schedule (`cmn_schedule`) entered directly at the device is faster than many maintenance schedules with conditions. That's what ServiceNow recommends.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| No conflict shown | Condition doesn't fit, or detection for this kind is off | Conflict properties |
| Conflict although the time is right | Time zone, or a *parent* device has other times | Look at the details of the conflict |

## Sources

- [Create schedules](https://www.servicenow.com/docs/r/it-service-management/change-management/t_CreateBlkoutMaintSched.html)
- [Recommendations for schedules](https://www.servicenow.com/docs/r/it-service-management/change-management/configuring-maintenance-schedules-best-practices.html)
- [Kinds of schedules](https://www.servicenow.com/docs/r/it-service-management/change-management/schedule-types-conflict-detection.html)

## See also

- [Pre-Maintenance Checks](../pre-checks/index.md)
- [Change Risk Assessment](../../change-management/risk/index.md)
