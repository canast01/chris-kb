---
tags:
  - servicenow
  - learning-path
description: "ServiceNow learning path: for people who work on tickets and for administrators, with exercises on a free developer instance."
---
# ServiceNow — Learning Path

<div class="kb-summary">
What to read in which order, depending on whether you work **with** ServiceNow or look after the platform.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

a: "Everybody:\nhow it works"
w: "I work with it:\nincidents, changes"
p: "I run it:\nsetup, security,\noperations"
e: "Practice on your\nown instance"

a -> w -> e
a -> p -> e
```

## For everybody: one hour

1. [How It Works](../architecture/how-it-works/index.md): tables, records, states
2. [Standards](../architecture/design-standards/index.md): priorities and names

## Work with tickets

| Step | Read | Then you can |
|---|---|---|
| 1 | [Incident Triage](../incident-management/triage/index.md), [Impact](../incident-management/impact/index.md) | Set the right priority and group |
| 2 | [Resolution](../incident-management/resolution/index.md), [Communications](../incident-management/communications/index.md) | Resolve it and inform people |
| 3 | [Change Request](../change-management/change-request/index.md), [Deployment Procedure](../change-management/deployment-procedure/index.md), [Backout Plan](../change-management/backout-plan/index.md) | Write a change that gets approved |
| 4 | [Maintenance Windows](../maintenance-windows/index.md) | Plan an interruption |
| 5 | [Templates](../templates/index.md) | Save time |

## Run the platform

| Step | Read | Then you can |
|---|---|---|
| 1 | [Initial Instance Setup](../deploy/index.md), [Ports](../architecture/ports.md) | Set up an instance and a MID Server |
| 2 | [Authentication](../security/authentication/index.md), [Access Control](../security/access-control/index.md) | Control who may do what |
| 3 | [CMDB](../asset-inventory/cmdb/index.md), [Configuration Management](../asset-inventory/configuration-management/index.md) | Keep the inventory correct |
| 4 | [Integrations](../architecture/integrations/index.md), [CLI Reference](../operations/cli-reference/index.md) | Connect other systems |
| 5 | [Health Checks](../operations/health-checks/index.md), [Backup & Restore](../operations/backup-restore/index.md), [Install & Upgrade](../operations/install-upgrade/index.md) | Keep it running |
| 6 | [Common Issues](../troubleshooting/common-issues/index.md), [Diagnostics](../troubleshooting/diagnostics/index.md) | Find errors |

## Practice

Get a free instance at [developer.servicenow.com](https://developer.servicenow.com/), and don't put any real data in it.

- [ ] Create an incident, change impact and urgency, and watch the priority
- [ ] Impersonate a user without a role: what do they see?
- [ ] Create a normal change and take it through all states
- [ ] Add a field to a form in an update set
- [ ] Write an access rule for this field and test it with two users
- [ ] Read an incident with `curl` and OAuth
- [ ] Look at the relationships of a server in the dependency view
- [ ] Build a small flow: with priority 1, a task is created

If you can explain **why** a user doesn't see a field, you've understood the most important part.

## See also

- [ServiceNow — Frequently Asked Questions](../operations/faq.md)
