---
tags:
  - architecture
  - linux
  - postgresql
description: "PostgreSQL architecture: processes and memory, the write-ahead log, replication, high availability, drivers and ports."
---
# PostgreSQL — Architecture

<div class="kb-summary">
How PostgreSQL stores data, stays available and connects to other systems.

*Applies to: PostgreSQL 15 to 19 on Linux*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Processes, memory, the write-ahead log, old row versions and replication.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>High availability, connections, memory settings and backup.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Drivers, PgBouncer, monitoring, logical replication and backup tools.</span>
</a>

<a class="kb-card" href="ports/">
  <strong>Ports</strong>
  <span>Firewall ports for clients, standbys and tools.</span>
</a>

</div>

## Two kinds of replication

| | Streaming (physical) | Logical |
|---|---|---|
| Copies | The whole server, all databases | The tables you choose |
| The copy is | Read-only | A normal server that you can write to |
| Versions | The same major version on both | Can be different, so it helps with upgrades |
| New tables and columns | Copied | **Not copied.** You make the change on both sides |
| Use it for | High availability | Moving or sharing some data |

**Neither replaces a backup.** A deleted row is deleted on the standby too. See [Backup and Restore](../operations/backup-restore.md).

Sources: [streaming replication](https://www.postgresql.org/docs/current/warm-standby.html), [logical replication](https://www.postgresql.org/docs/current/logical-replication.html)
