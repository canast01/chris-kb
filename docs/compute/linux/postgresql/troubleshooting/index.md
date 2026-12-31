---
tags:
  - troubleshooting
  - linux
  - postgresql
search:
  boost: 1.5
description: "Fix PostgreSQL problems: connections, slow queries, locks, replication delay, a full WAL disk and damaged data."
---
# PostgreSQL — Troubleshooting

<div class="kb-summary">
Find out why PostgreSQL is down, slow or behind, without losing data.

*Applies to: PostgreSQL 15 to 19 on Linux*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="common-issues/">
  <strong>Common Issues</strong>
  <span>The usual problems and the safe first step for each one.</span>
</a>

<a class="kb-card" href="diagnostics/">
  <strong>Diagnostics</strong>
  <span>Steps to find the cause, and what to collect.</span>
</a>

<a class="kb-card" href="known-issues/">
  <strong>Known Issues</strong>
  <span>Look up an error message.</span>
</a>

<a class="kb-card" href="escalation/">
  <strong>Escalation</strong>
  <span>What to collect, and where to get help.</span>
</a>

</div>

!!! danger "Never delete files in pg_wal by hand"
    When the disk is full, `pg_wal` can look like the place to clean up. **Deleting files there can destroy the database.** Find what keeps them: a failed archive command, or a replication slot that nobody reads. See [Common Issues](common-issues.md).
