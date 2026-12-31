---
tags:
  - security
  - linux
  - postgresql
description: "Secure PostgreSQL: pg_hba.conf sign-in rules, SCRAM passwords, roles, TLS, encryption and audit logging."
---
# PostgreSQL — Security

<div class="kb-summary">
Control who can connect, what they can do, and how data is protected on the network and on disk.

*Applies to: PostgreSQL 15 to 19 on Linux*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="authentication/">
  <strong>Authentication</strong>
  <span>Who can connect, from where, and how they sign in.</span>
</a>

<a class="kb-card" href="access-control/">
  <strong>Access Control</strong>
  <span>Roles, permissions and rules for single rows.</span>
</a>

<a class="kb-card" href="encryption/">
  <strong>Encryption</strong>
  <span>TLS for connections, and protecting data on disk and in backups.</span>
</a>

<a class="kb-card" href="hardening/">
  <strong>Hardening</strong>
  <span>Limit the network, superusers and extensions, and log what matters.</span>
</a>

</div>

!!! warning "MD5 passwords are going away"
    PostgreSQL has deprecated MD5 passwords and will remove them in a later version. Move to `scram-sha-256` before you upgrade. See [Authentication](authentication.md) and [the official notice](https://www.postgresql.org/docs/current/auth-password.html).
