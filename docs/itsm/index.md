---
tags:
  - itsm
description: "ITSM and team tools: which system for which work, how a fault becomes a change, and the end of Atlassian Data Center."
---
# ITSM

<div class="kb-summary">
Tickets, changes, documents and code: ServiceNow, Jira, Confluence and Git.

*Applies to: ServiceNow, Jira, Confluence and Git*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="servicenow/">
  <strong>ServiceNow</strong>
  <span>Incidents, changes, requests and the CMDB.</span>
</a>

<a class="kb-card" href="jira/">
  <strong>Jira</strong>
  <span>Projects, tasks, boards and reports.</span>
</a>

<a class="kb-card" href="confluence/">
  <strong>Confluence</strong>
  <span>Spaces, pages and search.</span>
</a>

<a class="kb-card" href="git/">
  <strong>Git</strong>
  <span>Versions, branches, GitLab and GitHub.</span>
</a>

</div>

!!! warning "Jira and Confluence Data Center end on 28 March 2029"
    Plan the move early: [Jira](jira/index.md) and [Confluence](confluence/index.md).

## From a fault to a change

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
i: "Incident\nget it working again"
p: "Problem\nfind the cause"
c: "Change\nrepair it for good"
k: "Knowledge\nwrite it down"
i -> p: "it comes back"
p -> c -> k
```

## Which one for what?

| You have | It belongs in |
|---|---|
| Something is broken | Incident |
| Somebody needs something normal, such as access | Request |
| You want to change something in production | Change |
| The same fault again and again | Problem |
| Work for your own team | Jira |
| Instructions that others should find | Confluence, or the knowledge base in ServiceNow |
| Code and settings | Git |

Put the **number of the change** in the Git commit. Then everybody can later see why something was changed.

Sources: [Atlassian Data Center](https://www.atlassian.com/licensing/data-center-end-of-life).
