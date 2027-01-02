---
tags:
  - terraform
description: "Terraform for administrators: describe servers and networks in files, see the changes first, then apply them."
---
# Terraform

<div class="kb-summary">
Describe your servers and networks in files. Terraform shows what would change, and then makes the change.

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="architecture/"><strong>Architecture</strong><span>How it works, what it connects to, and our standards.</span></a>
<a class="kb-card" href="deploy/"><strong>Deploy</strong><span>Install it, store the state safely, and use it as a team.</span></a>
<a class="kb-card" href="operations/"><strong>Operations</strong><span>Health checks, daily tasks, commands, upgrades and backup.</span></a>
<a class="kb-card" href="security/"><strong>Security</strong><span>Who gets in, who may do what, encryption and hardening.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Common problems, diagnosis, and getting help.</span></a>
<a class="kb-card" href="learning-path/"><strong>Learning Path</strong><span>New to Terraform? Read the pages in this order.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
w: "Write the code"
p: "terraform plan:\nsee the changes"
r: "Read it. Is\nanything deleted?"
a: "terraform apply"
w -> p -> r -> a
```

