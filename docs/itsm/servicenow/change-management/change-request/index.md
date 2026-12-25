---
tags:
  - servicenow
  - change-management
description: "ServiceNow change request: choose the type, fields that matter, the states from New to Closed, risk and conflicts, and a filled-in example."
---
# Change Request (RFC)

<div class="kb-summary">
A good change request answers five questions: what, why, when, what could go wrong, and how do we get back?

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

n: "New"
as: "Assess:\ntechnical check"
au: "Authorize:\nCAB"
s: "Scheduled"
i: "Implement"
r: "Review"
c: "Closed"

n -> as -> au -> s -> i -> r -> c
n -> s: "standard"
n -> au: "emergency"
```

## Which type?

| Type | Approval | For |
|---|---|---|
| **Standard** | Already given with the template | Often, small, always the same: [catalog](../standard-changes/index.md) |
| **Normal** | Technical check, then CAB | Everything else |
| **Emergency** | CAB approval group, without *Assess* | Service is down or in acute danger: [Emergency](../emergency-changes/index.md) |

## Create it

**Change** → **Create New**. Or from an incident or problem: right-click the header → **Create Normal Change**. Then they're connected. Role: `itil` or `sn_change_write`.

| Field | What belongs in it |
|---|---|
| **Short description** | Verb, thing, place: *Update firmware of core switch 2, data center North* |
| **Configuration item** | The real device or service. Without it, ServiceNow finds no conflicts |
| **Planned start and end date** | Including tests **and** the time to go back |
| **Justification** | What happens if we don't do it? |
| **Implementation plan** | Numbered steps that a colleague could follow |
| **Risk and impact analysis** | Who notices what, in the worst case? |
| **Backout plan** | Steps back, duration, and the latest time for the decision |
| **Test plan** | How do you prove that it works? Who tests? |

After approval, the fields are locked. If you have to change something important, the change goes back to *New* and is approved again. That's intended.

## Example

```text
Short description:   Update firmware of core switch 2, data center North
Justification:       Security hole in the present version; vendor recommends the update
Implementation plan: 1. Save the configuration, compare with yesterday's
                     2. Check that core switch 1 is active for all networks
                     3. Load the firmware, restart (about 12 minutes)
                     4. Check ports, routes and neighbors against the list in the attachment
Risk and impact:     No failure expected, because switch 1 takes over.
                     Worst case: network of the data center is down until the way back is done
Backout plan:        Start the old firmware from the second partition, 15 minutes.
                     Decision at 23:15 at the latest
Test plan:           Monitoring green, 5 test servers reachable, telephone works.
                     Tester: network on-call
```

## Risk and conflicts

- **Risk:** ServiceNow calculates it from rules (*Risk Calculator*) and, if set up, from questions you answer (*Risk Assessment*). With both, the **higher** value counts.
- **Conflicts:** ServiceNow looks whether the device, or one it depends on, already has a change, is outside its maintenance window or in a blackout period. This needs configuration item, start and end.

A conflict is a hint. You can still go on, but write down why.

## During and after

1. **Implement** when you start, not hours later. Then others see it.
2. Note deviations from the plan in the work notes, with time.
3. **Review:** did it work? Enter the close code honestly. *Successful with issues* helps more than a nice statistic.
4. Update the configuration item if version, place or owner changed.

To repeat a change, use **Copy Change** in the menu of the old one, and check every field. Standard changes can't be copied; create them from the catalog.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Fields can't be edited | Already approved | Ask for it to go back to *New*, or copy it |
| Nobody approves | Wrong or empty group | Look at the related list **Approvers** |
| No conflicts found although there are some | Configuration item or its relationships are missing | [CMDB](../../asset-inventory/cmdb/index.md) |

## Sources

- [Create a change request](https://www.servicenow.com/docs/r/it-service-management/change-management/t_CreateAChange.html)
- [States](https://www.servicenow.com/docs/r/it-service-management/change-management/c_ChangeStateModel.html)
- [Risk](https://www.servicenow.com/docs/r/it-service-management/change-management/c_RskAsmtCalc.html)
- [Conflicts](https://www.servicenow.com/docs/r/it-service-management/change-management/c_ConflictDetection.html)

## See also

- [Risk Assessment](../risk/index.md)
- [Backout Plan](../backout-plan/index.md)
