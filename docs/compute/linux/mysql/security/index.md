---
tags:
  - security
  - linux
  - mysql
description: "Secure MySQL: accounts and roles, sign-in methods, TLS, encryption, hardening and audit records."
---
# MySQL / MariaDB — Security

<div class="kb-summary">
Control who can connect, what they can do, and how data is protected on the network and on disk.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="access-control/">
  <strong>Access Control</strong>
  <span>Accounts, roles and the rights to be careful with.</span>
</a>

<a class="kb-card" href="authentication/">
  <strong>Authentication</strong>
  <span>Sign-in methods, password rules and lockouts.</span>
</a>

<a class="kb-card" href="encryption/">
  <strong>Encryption</strong>
  <span>TLS, encrypted tables and protected backups.</span>
</a>

<a class="kb-card" href="hardening/">
  <strong>Hardening</strong>
  <span>Limit the network, clean up accounts and record who does what.</span>
</a>

</div>

!!! note "FLUSH PRIVILEGES is rarely needed"
    `CREATE USER`, `GRANT` and `REVOKE` work at once. You need `FLUSH PRIVILEGES` only if someone changed the system tables directly, and **nobody should do that**.
