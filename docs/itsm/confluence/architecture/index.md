---
tags:
  - architecture
  - confluence
description: "How Confluence Data Center fits together: load balancer, nodes, database, shared home, search index, shared editor and backup."
---
# Confluence — Architecture

<div class="kb-summary">
The parts of Confluence Data Center, and how they work together.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a page says so*
</div>


<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>The parts of Confluence, and what happens when one fails.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Jira, webhooks, API, directories and sign-in services.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Our rules for servers, spaces, pages and labels.</span></a>
</div>

## How the Parts Fit Together

```d2
direction: right
u: "People"
lb: "Load balancer"
n: "Confluence nodes"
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
| Nodes | Run Confluence and the shared editor. Each has its own search index |
| Database | Holds pages, rights and settings. There's only one |
| Shared home | Holds attachments and keys. There's only one |

More: [How it works](how-it-works/index.md).

## See also

- [Ports](ports.md)
- [Initial Deployment](../deploy/index.md)
- [Hardening](../security/hardening/index.md)
