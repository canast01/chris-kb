---
tags:
  - servicenow
  - change-management
description: "ServiceNow change procedures: create a change, check conflicts and risk, approve or reject, implement, review, close, cancel, and run a CAB meeting."
---
# ServiceNow — Change Management Procedures

<div class="kb-summary">
Everyday work with changes in ServiceNow, step by step: create, approve, implement, close, and hold the CAB meeting.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

## Before you begin

| Task | Role |
|---|---|
| Create and work on changes | `itil` or `sn_change_write` |
| Approve | `approval_user` |
| Manage templates and rules | `change_manager` |

```d2
direction: right

c: "Create"
k: "Conflicts\nand risk"
a: "Approval"
i: "Implement"
r: "Review"
x: "Close"

c -> k -> a -> i -> r -> x
a -> c: "rejected"
```

## Create a change

1. **Change** → **Create New** → **Normal**, **Standard** or **Emergency**. Or right-click the header of an incident or problem.
2. Fill in the fields. What belongs in them: [Change Request](../change-request/index.md).
3. **Save**. Add more devices in the related list **Affected CIs**.

## Check conflicts and risk

1. Section **Conflicts** → **Check Conflicts**. It needs configuration item, start and end.
2. For each conflict: choose another time, or write down why it isn't a problem.
3. Answer the questions of the risk assessment, if your company uses it.
4. **Request Approval**.

## Approve or reject

1. **Service Desk** → **My Approvals**.
2. Read plan, way back and conflicts. What to look for: [Change Approval](../change-approval/index.md).
3. **Approve**, or **Reject** with a reason that helps.

After approval, the change goes to *Scheduled*. After a rejection, it goes back to *New*.

!!! note "People with only the role approval_user"
    They can't open the change itself. They only see number, person, device, type, dates,
    risk and impact. So put the most important things in the short description.

## Implement

1. Select **Implement** when you start. ServiceNow creates two tasks: *Implement* and *Post implementation testing*.
2. Work through your plan. Write deviations in the work notes, with time.
3. Close both tasks.

## Review and close

1. Select **Review**. Open tasks that ServiceNow created itself are canceled. **Tasks that you created stay open**, and you have to close them first.
2. Test, and compare with what was planned.
3. Enter **Close code** and **Close notes**, then **Close**. See [Closeout](../closeout/index.md).

## Cancel

Menu in the header → **Cancel Change**, and give a reason. It ends up in the work notes. That's better than leaving old changes open: they show up as conflicts for others.

## CAB meeting

With the **CAB Workbench**:

1. Create a *CAB definition*: when, who, and with a filter which changes belong on the list.
2. ServiceNow builds the agenda and informs the requesters.
3. In the meeting: go through the list, look at the calendar, and approve or reject directly.
4. Write notes and share them.

## Changes nobody requested

If Service Mapping is used, ServiceNow can notice when a device was changed without a request. It then creates an emergency change marked *Unauthorized*. This is **off by default**. Ask first instead of blaming: often it's an automatic update.

## Verify

- **Change** → **Open**: is anything still in *Implement* whose end date has passed?
- Is anything in *Review* for more than a week?
- Are there changes without a configuration item?

## Sources

- [Process a change request](https://www.servicenow.com/docs/r/it-service-management/change-management/t_ProcessAChangeRequest.html)
- [CAB Workbench](https://www.servicenow.com/docs/r/it-service-management/change-management/cab-workbench.html)
- [Unauthorized changes](https://www.servicenow.com/docs/r/it-service-management/change-management/unauthorized-change-request.html)

## See also

- [Change Request (RFC)](../change-request/index.md)
- [Change Schedule: Maintenance Windows](../../maintenance-windows/index.md)
