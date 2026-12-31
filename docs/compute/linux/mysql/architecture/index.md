---
tags:
  - architecture
  - linux
  - mysql
description: "MySQL architecture: the InnoDB engine, the binary log, replication, high availability, drivers and ports."
---
# MySQL / MariaDB — Architecture

<div class="kb-summary">
How MySQL stores data, stays available and connects to other systems.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>The InnoDB engine, logs, queries and replication.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>High availability, memory, disks, tables and backup.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Drivers, ProxySQL, monitoring and backup tools.</span>
</a>

<a class="kb-card" href="ports/">
  <strong>Ports</strong>
  <span>Firewall ports for clients, replicas and tools.</span>
</a>

</div>

**Replication isn't a backup.** A deleted table is deleted on the replicas too. See [Backup and Restore](../operations/backup-restore.md).
