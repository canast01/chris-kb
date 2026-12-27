---
tags:
  - servicenow
  - architecture
description: "ServiceNow standards: priorities and target times, names for CIs, groups and accounts, CI classes, and rules for changes to the platform."
---
# ServiceNow — ITSM Standards

<div class="kb-summary">
Agreements that make the system understandable for everybody: names, priorities, times, and rules for changing the platform.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

s: "Use the\nstandard"
c: "Configure"
d: "Develop"
r: "Reason, owner,\nend date"

s -> c: "not enough"
c -> d: "not enough"
d -> r: "only with"
```

What's marked as an example here is a suggestion. Decide once, write it down, and stay with it.

## Priority

ServiceNow calculates it from impact and urgency. The delivered table:

| | Urgency 1 – High | Urgency 2 – Medium | Urgency 3 – Low |
|---|---|---|---|
| **Impact 1 – High** | 1 – Critical | 2 – High | 3 – Moderate |
| **Impact 2 – Medium** | 2 – High | 3 – Moderate | 4 – Low |
| **Impact 3 – Low** | 3 – Moderate | 4 – Low | 5 – Planning |

It's in **System Policy** → **Priority Lookup Rules**. More about it: [Business Impact Assessment](../../incident-management/impact/index.md).

## Target times (example)

| Priority | Response | Solution | Time counts |
|---|---|---|---|
| 1 | 15 minutes | 4 hours | Around the clock |
| 2 | 30 minutes | 8 hours | Around the clock |
| 3 | 4 hours | 3 working days | Working time |
| 4 | 1 working day | 10 working days | Working time |

A time only makes sense if somebody works then. Four hours around the clock without an on-call service is a promise nobody can keep. How it's set up: [SLA and Escalation](../../incident-management/escalation/index.md).

## Changes

Three types: *standard*, *normal*, *emergency*. States with the numbers that programs need:

| Number | State |
|---|---|
| -5 | New |
| -4 | Assess |
| -3 | Authorize |
| -2 | Scheduled |
| -1 | Implement |
| 0 | Review |
| 3 | Closed |
| 4 | Canceled |

These are the numbers of the delivered model. Check them if your company has its own models. More: [Change Request](../../change-management/change-request/index.md).

## Names (example)

| What | Rule | Example |
|---|---|---|
| Servers | Place, purpose, number. **The same as in DNS** | `lon-web-01` |
| Groups | Team and task | `Linux Operations` |
| Accounts for integrations | `svc_` and system | `svc_monitoring` |
| Update sets | Date, ticket, purpose | `2027-01-15 STRY0012345 New incident form` |
| Own tables and fields | ServiceNow adds `u_` or `x_`, then a clear word | `u_backup_class` |

- Lowercase in names of servers. DNS doesn't care, but many scripts and comparisons of lists do.
- **No status in the name** (`old`, `new`, `test2`). That's what fields are for.
- Discovery uses the real host name. If you type in another one, you get two entries.

## CI classes

| What | Table |
|---|---|
| Linux server, Windows server | `cmdb_ci_linux_server`, `cmdb_ci_win_server` |
| Virtual machine, also in the cloud | `cmdb_ci_vm_instance`, VMware: `cmdb_ci_vmware_instance` |
| Switch, router | `cmdb_ci_ip_switch`, `cmdb_ci_ip_router` |
| Database | `cmdb_ci_db_instance` and below |
| Application | `cmdb_ci_appl` |
| Service | `cmdb_ci_service` and below |

A VM has two entries: the *instance* in the hypervisor and the *server* with the operating system. They're connected by a relationship.

## Changing the platform

- [ ] Can the standard do it? Look in the Store and in the settings first
- [ ] Never change delivered rules and scripts. **Turn them off and copy them**, or extend them. Changed ones are skipped by upgrades, and you have to compare them by hand
- [ ] Own things in their own application (*scope*)
- [ ] No fixed `sys_id` in scripts: use system properties
- [ ] No `current.update()` in business rules: it can call itself endlessly
- [ ] Automatic tests (ATF) for what your company can't do without
- [ ] Reviewed by a second person
- [ ] Through development and test into production

The *Instance Scan* finds many violations automatically.

## Sources

- [State values of changes](https://www.servicenow.com/docs/r/it-service-management/change-management/state-model-activate-tasks.html)
- [Define a priority](https://www.servicenow.com/docs/r/it-service-management/incident-management/def-prio-lookup-rules.html)
- [Skipped records in an upgrade](https://www.servicenow.com/docs/r/platform-administration/upgrade-management/um-process-skipped-records.html)

## See also

- [ServiceNow — How It Works](../how-it-works/index.md)
- [CMDB Data Quality and Management](../../asset-inventory/cmdb/index.md)
