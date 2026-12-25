---
tags:
  - servicenow
  - change-management
description: "ServiceNow standard changes: what qualifies, how to propose a template, how to use it, and when to take the approval away again."
---
# ServiceNow — Standard Changes

<div class="kb-summary">
A standard change is approved once as a template. After that, everybody can use it without asking again.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

p: "Propose\na template"
a: "Change managers\napprove it once"
c: "Catalog"
u: "Use it:\nNew → Scheduled"
r: "Review the template\nevery year"

p -> a -> c -> u -> r
r -> c: "keep"
r -> p: "change it"
```

## Does it qualify?

All of these must be true:

- It has worked **at least three times** as a normal change, without problems. (The number is a proposal; agree on your own.)
- The steps are always the same and written down.
- If it goes wrong, few people notice, and the way back is short and tested.
- It's done often enough that a template pays off.

| Good candidates | Not candidates |
|---|---|
| Renew a TLS certificate | Upgrade of a database server |
| Add a disk to a VM | New firewall rule from the internet |
| Install monthly updates on test servers | Anything that's done for the first time |
| Add a switch to a rack | A security update against a running attack: that's an [emergency change](../emergency-changes/index.md) |

## Propose a template

Role: `itil`.

1. **Change** → **Standard Change** → **Standard Change Catalog** → **Template Management** → **Propose a new Standard Change Template**.
2. Fill in category, assignment group and the fixed values: implementation plan, backout plan, test plan.
3. Add the earlier changes under **Sample Change Requests**. The change managers look at them.
4. **Save**, then **Request Approval**. The state goes from *New* to *In Progress*.

Members of the change management group (`change_manager`) approve or reject. If approved, the template appears in the catalog. If rejected, it goes back to *New*.

## Use a template

1. **Change** → **Standard Change** → **Standard Change Catalog**, select category and template.
2. Add configuration item, start and end.
3. Save. The change goes from **New** straight to **Scheduled**, because *Assess* and *Authorize* aren't needed.

**If you have to do something that isn't in the template, stop.** Then it's no longer a standard change, and you need a normal one.

## When to take a template away

- A change with it failed or caused an incident. Withdraw it, find the cause, and only then allow it again.
- Nobody has used it for a year.
- The product or the environment has changed, for example a new version.

A published template isn't edited directly. A change to it is proposed and approved like a new one.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Template isn't in the list | Not approved yet, or you're not allowed to see it | Look at the proposal; access is set for each template |
| Change still asks for approval | It was created as *Normal* | Create it from the catalog |
| Conflict is shown | Standard changes can also collide with others | Choose another time |

## Sources

- [Standard change catalog](https://www.servicenow.com/docs/r/it-service-management/change-management/c_StandardChangeCatalogPlugin.html)
- [Propose a template](https://www.servicenow.com/docs/r/it-service-management/change-management/propose-standard-chg-template.html)
- [Use a template](https://www.servicenow.com/docs/r/it-service-management/change-management/t_RaiseNewStdCngeFmTempl.html)
- [Change types](https://www.servicenow.com/docs/r/it-service-management/change-management/change-types.html)

## See also

- [ServiceNow — Change Templates](../../templates/change-templates/index.md)
- [Change Request (RFC)](../change-request/index.md)
