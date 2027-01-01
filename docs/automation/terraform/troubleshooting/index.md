---
tags:
  - terraform
  - troubleshooting
description: "Fix Terraform problems: a locked state, a plan that deletes too much, sign-in errors and failed applies."
---
# Terraform — Troubleshooting

<div class="kb-summary">
A plan looks wrong, or an apply failed? Start here.

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="common-issues/"><strong>Common Issues</strong><span>Locks, sign-in, and plans that delete too much.</span></a>
<a class="kb-card" href="diagnostics/"><strong>Diagnostics</strong><span>Is it the code, the state or the platform?</span></a>
<a class="kb-card" href="known-issues/"><strong>Known Issues</strong><span>Error messages with cause and safe fix.</span></a>
<a class="kb-card" href="escalation/"><strong>Escalation</strong><span>Who can help, and what never to send.</span></a>
</div>

!!! warning "Don't edit the state file by hand"
    And don't unlock it before you know that nobody else is working. Run `terraform plan` first: it changes no real object.
