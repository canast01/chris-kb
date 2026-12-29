---
tags:
  - architecture
  - git
description: "How Git, GitLab and GitHub Enterprise Server fit together: clones, the server, pipelines and backup."
---
# Git — Architecture

<div class="kb-summary">
The parts of a Git setup, and how they work together.
</div>


<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Commits and branches, how long lost work stays, and what happens in a push.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Pipelines, Jira, webhooks, LDAP and SAML.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Our rules for branches, messages, tags and files.</span></a>
</div>

---

## How the Parts Fit Together

```d2
direction: right
p: "Your computer\na full copy"
s: "GitLab or GitHub\nthe shared copy"
c: "Pipeline\ntests and releases"
b: "Backup\non other storage"
p -> s: "push"
s -> p: "fetch"
s -> c
s -> b
```

| Part | What it does |
|---|---|
| Your clone | Has the files and the history. You can work without a network |
| Server | Shared copy, reviews, tickets and permissions |
| Pipeline | Tests each change |
| Backup | A dated copy. A clone isn't enough |

More: [How it works](how-it-works/index.md).

## See also

- [Ports](ports.md)
- [Environment Setup](../deploy/index.md)
- [Hardening](../security/hardening/index.md)
