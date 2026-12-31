---
tags:
  - linux
  - mysql
description: "MySQL on Linux guides: architecture, deployment, operations, security, backup, replication and troubleshooting."
---
# MySQL / MariaDB

<div class="kb-summary">
Plan, install, run, secure and restore MySQL on Linux, with notes on where MariaDB is different.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="architecture/">
  <strong>Architecture</strong>
  <span>How it works, design standards, integrations and ports.</span>
</a>

<a class="kb-card" href="deploy/">
  <strong>Deploy</strong>
  <span>Install MySQL and set it up safely.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>Health checks, procedures, upgrades, backup and scripts.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Accounts, sign-in, encryption and hardening.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Connections, slow queries, replication and damaged data.</span>
</a>

<a class="kb-card" href="learning-path/">
  <strong>Learning Path</strong>
  <span>New to MySQL? The order to read these pages in.</span>
</a>

<a class="kb-card" href="release-notes/">
  <strong>Release Notes</strong>
  <span>Versions, terms and upgrade paths.</span>
</a>

</div>

## MySQL and MariaDB are two products

MariaDB started as a copy of MySQL, but they have grown apart. **Don't assume that a command, setting or backup works on both.** These pages are written for MySQL.

| | MySQL | MariaDB |
|---|---|---|
| Transaction IDs (GTID) | Its own format | A different format |
| Hot backup tool | Percona XtraBackup | `mariadb-backup` |
| Cluster | InnoDB Cluster | Galera Cluster |

Check which one you have:

```sql
SELECT VERSION(), @@version_comment;
```

!!! warning "MySQL 8.0 is out of support"
    Support for MySQL 8.0 ended in **April 2026**. Plan the move to 8.4 LTS. See [Install and Upgrade](operations/install-upgrade.md).

Source: [MariaDB and MySQL differences](https://mariadb.com/kb/en/mariadb-vs-mysql-compatibility/)
