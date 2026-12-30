---
tags:
  - architecture
  - jira
description: "How Jira Data Center fits together: load balancer, nodes, database, shared home, search index and backup."
---
# Jira — Architecture

<div class="kb-summary">
The parts of Jira Data Center, and how they work together.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a page says so*
</div>


<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>The parts of Jira, and what happens when one fails.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Git, webhooks, API, directories and sign-in services.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Our rules for servers, projects, workflows and fields.</span></a>
</div>

## How the Parts Fit Together

```d2
direction: right
u: "People"
lb: "Load balancer"
n: "Jira nodes"
db: "Database"
sh: "Shared home"
b: "Backup"
u -> lb
lb -> n
n -> db
n -> sh
db -> b
sh -> b
```

| Part | What it does |
|---|---|
| Load balancer | Keeps each person on one node |
| Nodes | Run Jira. Each has its own search index |
| Database | Holds tickets and settings. There's only one |
| Shared home | Holds attachments and apps. There's only one |

More: [How it works](how-it-works/index.md).

## See also

- [Ports](ports.md)
- [Initial Deployment](../deploy/index.md)
- [Hardening](../security/hardening/index.md)
