---
tags:
  - servicenow
  - change-management
description: "ServiceNow emergency changes: when they are justified, the shorter way through the states, writing them down afterwards, and how to keep them rare."
---
# ServiceNow — Emergency Changes

<div class="kb-summary">
An emergency change is for when waiting does more damage than the risk of the change. It still needs approval and a record.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

n: "New"
a: "Authorize:\nemergency approval"
s: "Scheduled"
i: "Implement"
r: "Review:\nalways"
c: "Closed"

n -> a -> s -> i -> r -> c
```

The state *Assess* is left out. **Authorize isn't.**

## Is it an emergency?

| Situation | Type |
|---|---|
| Service is down, and the change repairs it | Emergency |
| Failure is certain if nothing is done now | Emergency |
| Security update against an attack that's running | Emergency |
| Somebody forgot to submit the change in time | **Normal**, with a later date |
| The project has a deadline | **Normal** |
| Regular monthly updates | [Standard](../standard-changes/index.md) or normal |

ServiceNow describes two cases: the damage has already happened (*fix on fail*), or it's about to happen (*fail or fail*).

## Create it

Best directly from the incident, because then both are connected: open the incident → right-click the header → **Create Emergency Change**.

Write in at least:

- What's broken, and since when?
- What exactly will be changed, on which configuration item?
- How do you get back?
- Who approved it, and when? A phone call is enough for a start, but its time and name belong in the record.

## If there's no time to write

1. Get approval by phone or chat from the person who may give it. **Decide who that is beforehand**, with a deputy.
2. Do the change. A second person watches and notes times and commands.
3. Create the record **on the same day**.

Step by step: [Emergency Change Procedure](../emergency-change/index.md).

## Afterwards, always

- Review within a few days: was it really an emergency? What was the cause?
- Temporary rules, rights and workarounds are removed, or get a normal change with a date.
- Test systems get the same change. Otherwise it's lost at the next deployment.

## Keep them rare

Look at the share each month: **Change** → **All**, group by *Type*. If it rises, there's a reason. Often normal changes take too long, or there are too few templates for standard changes.

## Sources

- [Change types](https://www.servicenow.com/docs/r/it-service-management/change-management/change-types.html)
- [States by type](https://www.servicenow.com/docs/r/it-service-management/change-management/normal-standard-emergency-states.html)
- [Create a change](https://www.servicenow.com/docs/r/it-service-management/change-management/t_CreateAChange.html)
- [Unauthorized changes](https://www.servicenow.com/docs/r/it-service-management/change-management/unauthorized-change-request.html)

## See also

- [Emergency Change Procedure](../emergency-change/index.md)
- [Change Approval](../change-approval/index.md)
