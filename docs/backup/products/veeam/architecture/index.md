---
tags:
  - architecture
  - veeam
description: "How Veeam Backup & Replication fits together: backup server, proxy, repository, scale-out repository and a locked second copy."
---
# Veeam — Architecture

<div class="kb-summary">
The parts of Veeam, and how they work together.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>




<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>What happens during a backup, and what each part does.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Hypervisors, storage snapshots and object storage.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Copies, sizes, locked backups, jobs and names.</span></a>
</div>

## How the Parts Fit Together

```d2
direction: right
b: "Backup server"
v: "vCenter
and ESXi"
p: "Proxy"
r: "Repository"
c: "Second copy,
locked"
b -> v: "plans"
v -> p: "data"
p -> r: "backup"
r -> c: "copy"
```

| Part | What it does |
|---|---|
| Backup server | Starts jobs, keeps settings and passwords |
| Proxy | Reads the data and makes it smaller |
| Repository | Stores the backups |
| Scale-out repository | Several repositories that act as one, with object storage behind them |
| Veeam ONE | Watches and reports. An extra product |

More: [How it works](how-it-works/index.md).

## See also

- [Ports](ports.md)
- [Initial Deployment](../deploy/index.md)
- [Hardening](../security/hardening/index.md)
