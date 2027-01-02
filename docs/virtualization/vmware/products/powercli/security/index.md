---
tags:
  - powercli
  - security
  - vmware
description: "How to protect PowerCLI sign-ins, accounts, scripts and encryption changes."
---
# PowerCLI — Security

<div class="kb-summary">
How to protect PowerCLI sign-ins, accounts, scripts and encryption changes.

*Applies to: VCF PowerCLI 9.1*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="access-control/">
  <strong>Access Control</strong>
  <span>RBAC roles, permission scoping, least-privilege automation accounts, and role auditing.</span>
</a>

<a class="kb-card" href="authentication/">
  <strong>Authentication</strong>
  <span>Safe sign-ins, saved passwords and certificate checks.</span>
</a>

<a class="kb-card" href="hardening/">
  <strong>Hardening</strong>
  <span>Session controls, connection security settings, script signing, and audit log review.</span>
</a>

<a class="kb-card" href="encryption/">
  <strong>Encryption</strong>
  <span>Encryption checks, and planning key changes safely.</span>
</a>

</div>

## In one picture

```d2
direction: down

protect_sign_ins: "Protect sign-ins" {shape: rectangle}
limit_access: "Limit access" {shape: rectangle}
check_certificates: "Check certificates" {shape: rectangle}
review_changes: "Review changes" {shape: rectangle}

protect_sign_ins -> limit_access
limit_access -> check_certificates
check_certificates -> review_changes
```


