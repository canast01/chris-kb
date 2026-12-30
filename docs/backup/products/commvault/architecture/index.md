---
tags:
  - architecture
  - commvault
description: "How Commvault fits together: CommServe, MediaAgents, access nodes, deduplicated storage and a locked second copy."
---
# Commvault — Architecture

<div class="kb-summary">
The parts of Commvault, and how they work together.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>




<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>What happens during a backup, and what each part does.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>VMware, storage snapshots, Data Domain and the cloud.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Copies, server sizes, plans, retention and names.</span></a>
</div>

## How the Parts Fit Together

```d2
direction: right
c: "CommServe"
s: "Server or
access node"
m: "MediaAgent"
p: "Primary copy"
o: "Second copy,
locked"
c -> s: "starts"
s -> m: "data"
m -> p: "backup"
p -> o: "copy"
```

| Part | What it does |
|---|---|
| CommServe | Starts jobs, and keeps settings and the list of backups. **Without it, no new job starts** |
| Command Center | The web interface |
| MediaAgent | Moves the data to the storage |
| Deduplication database | Knows which blocks are already stored |
| Access node | Reads virtual machines from vCenter |

More: [How it works](how-it-works/index.md).

## See also

- [Ports](ports.md)
- [Deploy](../deploy/index.md)
- [Hardening](../security/hardening/index.md)
