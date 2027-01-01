---
tags:
  - security
  - terraform
description: "Make Terraform safer: sign in without fixed keys, limit who may apply, and keep passwords out of the state."
---
# Terraform — Security

<div class="kb-summary">
Terraform can delete everything it manages. So decide who may run it, and keep passwords out of the state.

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="authentication/"><strong>Authentication</strong><span>Sign in to the clouds without fixed keys.</span></a>
<a class="kb-card" href="access-control/"><strong>Access Control</strong><span>Who may read the state, plan and apply.</span></a>
<a class="kb-card" href="encryption/"><strong>Encryption</strong><span>Passwords, state and plan files.</span></a>
<a class="kb-card" href="hardening/"><strong>Hardening</strong><span>Checks before each apply, and protection from deletion.</span></a>
</div>
