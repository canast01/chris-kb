---
tags:
  - servicenow
  - maintenance-windows
  - change-management
description: "Close a maintenance window: the right order, monitoring back on, tell on-call what changed, open tasks with a date, and a look the next morning."
---
# Maintenance Window Closeout

<div class="kb-summary">
The last 20 minutes decide whether Monday is quiet. Check, switch monitoring back on, inform, write down.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

t: "Tests are good"
m: "Monitoring on\nand green"
c: "Clean up"
i: "Inform"
o: "Handover\nto on-call"
n: "Look again\nnext morning"

t -> m -> c -> i -> o -> n
```

## In this order

1. **Test**, technically and by the department. See [Change Validation](../../change-management/change-validation/index.md).
2. **Switch monitoring on** and wait until all checks have run once. Look whether something was already red **during** the silence.
3. **Clean up:** temporary accounts, rules, files with passwords, test data.
4. **Is everything running that you stopped?** Jobs, backup, replication, load balancer, cluster nodes, antivirus.
5. **Inform** everybody who got the announcement.
6. **Hand over** to on-call.
7. ServiceNow: change to **Review**, enter times and result. See [Change Closeout](../../change-management/closeout/index.md).

Point 4 is forgotten most often. Write down during the work what you stop, then you have the list.

## Text for on-call

```text
Tonight 22:00 to 23:10: database servers db01 and db02 updated to 16.9.  CHG0031234
Everything tested. Possible effects: slower queries until about 6:00, because statistics are rebuilt.
If something happens: go back is possible until Tuesday, see plan step 7.
Call: <name>, <phone>, any time until Monday 8:00.
```

## What wasn't finished

| Situation | Do |
|---|---|
| No time left | New change with a date. The state in between must be stable |
| Didn't work | Go back, close as *Unsuccessful*, look for the cause |
| Only one of two nodes is done | **At most a few days.** Many clusters don't allow different versions for long |
| Snapshot is still there | Task for deleting it, in 1 to 3 days |

## The next morning

- Did the backup run tonight?
- Did the night jobs work?
- New messages at the service desk?
- Is response time under load as before?

Only then close the change.

## 15 minutes together

After larger evenings, in the same week: What took longer than planned? What was missing in the plan? What do we do differently? Change the plan or template **at once**, otherwise it's forgotten by next time.

## Sources

- [Process a change request](https://www.servicenow.com/docs/r/it-service-management/change-management/t_ProcessAChangeRequest.html)

## See also

- [Maintenance Window Execution](../execution/index.md)
- [Change Validation](../../change-management/change-validation/index.md)
