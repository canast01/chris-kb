---
tags:
  - servicenow
  - architecture
description: "How ServiceNow works: separate instances, tables that inherit fields, access rules, business rules and flows, update sets, and the MID Server queue."
---
# ServiceNow — How It Works

<div class="kb-summary">
Almost everything in ServiceNow is a record in a table: incidents, users, servers, and even rules and forms.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

u: "Browser,\nmobile app"
i: "Instance" {
  a: "Application"
  d: "Database"
  q: "ECC queue"
  a -> d
  a -> q
}
m: "MID Server"
t: "Your servers"

u -> i.a: "HTTPS"
m -> i.q: "asks for work,\nHTTPS from inside"
m -> t: "SSH, WMI,\nSNMP, REST"
```

## Instances

Each customer gets their own instances with their own database. Several are usual:

| Instance | For |
|---|---|
| Development | Build and try |
| Test | Check with users, rehearse upgrades |
| Production | Real work |

Changes to settings go from left to right, **data** goes from production back to the others by [cloning](../../operations/backup-restore/index.md). Never build directly in production.

## Tables

Tables inherit from each other. *Incident*, *Change Request* and *Problem* extend the table *Task*. That's why all of them have a number, a state, *Assigned to* and work notes.

| Table | Content |
|---|---|
| `task` | Parent of all work |
| `incident`, `change_request`, `problem` | The processes |
| `sys_user`, `sys_user_group` | People and groups |
| `cmdb_ci` | Devices and services |
| `sys_dictionary` | Definition of all fields |

Type `incident.list` in the navigator and press Enter: it opens the list of a table directly.

Each record has a **sys_id**, 32 characters that never change. Numbers such as `INC0012345` are for people, the `sys_id` is for programs.

## What happens when a record is saved?

1. **In the browser:** UI policies and client scripts, for example mandatory fields.
2. **On the server:** [access rules](../../security/access-control/index.md), then *business rules*, before and after saving.
3. **In the background:** flows, notifications, SLAs.

A check in the browser is only convenience. A program that uses the API never sees it. **Everything that matters must be checked on the server.**

## Flows, business rules, scripts

| Tool | Use it for |
|---|---|
| Flow Designer | Processes with several steps, approvals, connections. The first choice |
| Business rule | A small check or calculation at the moment of saving |
| Client script, UI policy | Help while filling in a form |
| Scheduled job | Something regular |

The more standard functions you use, the easier every upgrade will be.

## Update sets

They collect changes to **settings**, such as forms, rules and scripts, to move them to another instance. Data, such as users, groups and CIs, isn't included.

1. Create an update set with a clear name and select it. **Never work in *Default*.**
2. Build.
3. Set it to *Complete*.
4. In the target instance: retrieve, **Preview**, solve each problem, **Commit**.

Several belong together? Put them in a batch, so that the order is right.

## MID Server

A small Java program in your network. It asks the instance for work, does it and sends back the result. The instance never connects to your network. More: [Integrations](../integrations/index.md) and [Ports](../ports.md).

## Upgrades

New releases are named after places, in alphabetical order: Xanadu, Yokohama, Zurich, and then again from A: Australia, Brazil. How it's done: [Install & Upgrade](../../operations/install-upgrade/index.md).

## Sources

- [MID Server requirements](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/r_MIDServerSystemRequirements.html)
- [Cloning](https://www.servicenow.com/docs/r/platform-administration/exploring-instance-clone.html)

## See also

- [ServiceNow — ITSM Standards](../design-standards/index.md)
- [ServiceNow — Learning Path](../../learning-path/index.md)
