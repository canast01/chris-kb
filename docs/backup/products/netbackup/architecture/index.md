---
tags:
  - architecture
  - netbackup
description: "How NetBackup fits together: primary server, catalog, media servers, clients, deduplicated storage and a locked second copy."
---
# NetBackup — Architecture

<div class="kb-summary">
The parts of NetBackup, and how they work together.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>




<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>What happens during a backup, and what each part does.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>VMware, databases, file servers and cloud storage.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Copies, sizes, locked backups, policies and names.</span></a>
</div>

## How the Parts Fit Together

```d2
direction: right
p: "Primary server
and catalog"
c: "Client"
m: "Media server"
s: "Storage
(MSDP)"
o: "Second copy,
locked"
p -> c: "starts"
c -> m: "data"
m -> s: "backup"
s -> o: "copy"
```

| Part | What it does |
|---|---|
| Primary server | Starts jobs, and keeps settings and the catalog |
| Catalog | Knows which backup is where. **Without it, you can't easily restore** |
| Media server | Moves the data to the storage |
| Client | The software on a protected server |
| MSDP | Storage that saves each block only once |

More: [How it works](how-it-works/index.md).

## See also

- [Ports](ports.md)
- [Deploy](../deploy/index.md)
- [Hardening](../security/hardening/index.md)
