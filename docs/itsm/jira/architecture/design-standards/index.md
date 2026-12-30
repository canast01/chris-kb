---
tags:
  - jira
  - architecture
description: "Simple standards for Jira: server sizes, project keys, workflows, fields, permissions and shared settings that stay easy to manage."
---
# Jira — Architecture Standards

<div class="kb-summary">
Simple rules that keep Jira fast and easy to manage.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
a: "Few shared\nsettings"
b: "Simple\nworkflows"
c: "Few custom\nfields"
d: "Regular\nclean-up"
a -> b
b -> c
c -> d
```

These are **our rules**, not limits from Atlassian. Lines with a link come from Atlassian.

## Servers

| Topic | Rule |
|---|---|
| Small site | For up to 100 projects, 5,000 tickets and 200 people, Atlassian says [8 GB of memory is enough](https://confluence.atlassian.com/adminjiraserver/jira-applications-installation-requirements-938846826.html) |
| Bigger | Measure first. Give Jira more memory only if the numbers show a need |
| Processor | x86, 64 bit. Atlassian supports nothing else |
| Cluster | Use it if a stopped node must not stop the work. At least two nodes, and each must carry the full load alone |
| Database | On its own server. Never use the built-in H2 for real work |
| Local home | Fast **local** disk. No NFS |

## Projects

- **Key:** 2 to 10 capital letters, such as `AUTH` or `PLAT`. Avoid JQL words such as `AND` or `IN`
- **Name:** what it is, not who is in the team. Teams change
- **Owner:** each project has one named person
- **Old projects:** archive them. Don't delete them. [This script](../../operations/scripts/index.md#old-projects) finds them

## Shared Settings

Workflows, permissions, notifications and screens are *schemes*. **Many projects can share one scheme. If you change it, all of them change.**

- Have a few standard schemes. Two are enough for many companies: one for software, one for operations
- Give rights to **roles** in the scheme, and put **groups** in the roles. Then the scheme never changes when people change
- Before you change one, look at its **Projects** column. To change one project only, copy the scheme first

## Workflows

| Software | Operations |
|---|---|
| To Do | New |
| In Progress | Assigned |
| In Review | In Progress |
| Done | Waiting |
| | Resolved |
| | Closed |

- Use as few statuses as you can. Each one needs someone who looks at it
- Set a **Resolution** when work ends, and **clear it** when a ticket opens again. If you forget, reports are wrong
- `Blocked` works better as a flag than as a status, because the ticket keeps its place

## Custom Fields

Every field makes the search index bigger and slower.

- Look for an existing field first
- Limit each field to the projects that need it (its *context*)
- See which ones cost most: **System > Clustering > Actions > Custom field indexing**
- Atlassian publishes [numbers above which Jira may get slow](https://confluence.atlassian.com/adminjiraserver/jira-software-guardrails-1141488685.html)

## Filters and Dashboards

- Share with a **role or group**. Never with everyone on the web
- Name them `<team> - <purpose>`
- For a daily board, limit the filter: `project = PROJ AND (statusCategory != Done OR updated >= -14d)`

## See also

- [Access Control](../../security/access-control/index.md)
- [Procedures](../../operations/procedures/index.md)
- [How It Works](../how-it-works/index.md)
