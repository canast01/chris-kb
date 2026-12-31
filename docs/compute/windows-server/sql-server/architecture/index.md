---
tags:
  - architecture
  - windows
  - sql-server
description: "SQL Server architecture: how data is stored, availability groups and failover clusters, sizing, drivers and ports."
---
# SQL Server — Architecture

<div class="kb-summary">
How SQL Server stores data, stays available and connects to other systems.

*Applies to: SQL Server 2019 / 2022 / 2025 on Windows Server*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Memory, the transaction log, crash recovery, availability groups and query plans.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>High availability, editions and limits, disks, memory and tempdb.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>App drivers and encryption, linked servers, SSIS, reports and monitoring.</span>
</a>

<a class="kb-card" href="ports/">
  <strong>Ports</strong>
  <span>Firewall ports for clients, availability groups and clusters.</span>
</a>

</div>

## Availability group or failover cluster?

| | Availability group | Failover cluster instance |
|---|---|---|
| What moves | Chosen databases | The whole instance, with logins and jobs |
| Copies of the data | One for each replica | **One**, on shared storage |
| Readable copy | Yes, with Enterprise edition | No |
| Standard edition | 2 replicas, 1 database per group | 2 nodes |

**Neither replaces a backup.** See [Backup and Restore](../operations/backup-restore.md).

Sources: [editions and features](https://learn.microsoft.com/en-us/sql/sql-server/editions-and-components-of-sql-server-2025),
[failover cluster instances](https://learn.microsoft.com/en-us/sql/sql-server/failover-clusters/windows/always-on-failover-cluster-instances-sql-server),
[availability groups](https://learn.microsoft.com/en-us/sql/database-engine/availability-groups/windows/overview-of-always-on-availability-groups-sql-server)
