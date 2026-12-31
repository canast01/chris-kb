---
tags:
  - troubleshooting
  - linux
  - mysql
search:
  boost: 1.5
description: "Fix MySQL problems: connections, slow queries, locks, replication, a full disk and damaged data."
---
# MySQL / MariaDB — Troubleshooting

<div class="kb-summary">
Find out why MySQL is down, slow or behind, without losing data.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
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

!!! danger "Two things not to do"
    - **Never delete binary logs with `rm`.** Use `PURGE BINARY LOGS`, and first check that every replica and backup has read them.
    - **Don't start with `innodb_force_recovery`** before you have a copy of the data files. Values of 4 or more can damage data for good. See [the official guide](https://dev.mysql.com/doc/refman/8.4/en/forcing-innodb-recovery.html).
