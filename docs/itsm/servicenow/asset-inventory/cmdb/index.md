---
tags:
  - servicenow
  - cmdb
description: "ServiceNow CMDB: classes and tables, relationships, what belongs in it, sources with priorities, goals for data quality, and queries that find gaps."
---
# CMDB Data Quality and Management

<div class="kb-summary">
The CMDB answers one question: what happens if this fails? It only can if relationships and owners are right.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: down

s: "Service:\nonline shop"
a: "Application"
d: "Database"
v1: "VM app01"
v2: "VM db01"
h: "ESXi cluster"
t: "Storage"

s -> a: "depends on"
a -> d: "depends on"
a -> v1: "runs on"
d -> v2: "runs on"
v1 -> h: "virtualized by"
v2 -> h: "virtualized by"
h -> t: "uses"
```

## Structure

Every entry is a *configuration item* (CI). Its class decides the table. Tables inherit fields from the one above:

| Table | Contains |
|---|---|
| `cmdb_ci` | Everything |
| `cmdb_ci_computer` | Computers |
| `cmdb_ci_server` | Servers |
| `cmdb_ci_linux_server`, `cmdb_ci_win_server` | Servers by system |
| `cmdb_ci_vm_instance` | Virtual machines |
| `cmdb_ci_service` | Services |
| `cmdb_rel_ci` | Relationships: *parent*, *child*, *type* |

Always choose the most exact class. A Linux server entered as *Computer* is missing in every report about servers.

## What belongs in it?

Ask for each kind: **who makes which decision with it?** No answer? Then leave it out. Start with production servers, their applications and the ten most important services. A small correct CMDB is better than a large wrong one.

## Relationships

A relationship has two directions with their own names, for example *Runs on::Runs* or *Depends on::Used by*. At least these should be there:

- Service → application
- Application → server and database
- VM → cluster → storage

Test it with real life: take the last large failure. Would the map have shown who's affected?

## Sources

| Source | For |
|---|---|
| Discovery | Servers, network, storage in your own network |
| Service Graph connectors | AWS, Azure, Microsoft Intune, monitoring tools and others |
| Service Mapping | Relationships of a service |
| By hand | Owner, importance, everything a scanner can't see |

**Automatic values win over manual ones**, except for owner and purpose. Set that as a reconciliation rule. Details: [Configuration Management](../configuration-management/index.md).

## Goals

Examples to adapt:

| What | Goal |
|---|---|
| Servers with owner and support group | 100 % |
| Seen by Discovery in the last 14 days | More than 95 % |
| Duplicates | None |
| Important services with a complete map | 100 % |

## Find gaps

In a list, right-click the last filter → **Copy query** gives you the text for a query. Or directly in the filter navigator:

```text
cmdb_ci_server.list
```

| Search | Query |
|---|---|
| Running servers without an owner | `operational_status=1^owned_byISEMPTY` |
| Without a support group | `operational_status=1^support_groupISEMPTY` |
| Not seen for 30 days | `operational_status=1^last_discovered<javascript:gs.daysAgoStart(30)` |

Save them as reports and send them to the responsible people each month.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Nobody trusts it | Too much, too old | Smaller scope, automatic sources |
| Same server three times | Several imports without identification | [Clean up](../cleanup/index.md) |
| Map ends at the server | Applications missing | Service Mapping, or by hand for the ten most important |

## Sources

- [Identification rules](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/c_IdentificationRules.html)
- [Health scores](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/r_CMDBHealthMetrics.html)

## See also

- [Inventory — Environment Mapping](../environment-mapping/index.md)
- [Asset Audit Process](../audit/index.md)
