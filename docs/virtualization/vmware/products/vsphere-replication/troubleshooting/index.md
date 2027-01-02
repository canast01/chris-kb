---
tags:
  - troubleshooting
  - vmware
  - vsphere-replication
search:
  boost: 1.5
description: "How to find replication problems without risking either VM copy."
---
# vSphere Replication — Troubleshooting

<div class="kb-summary">
How to find replication problems without risking either VM copy.

*Applies to: vSphere Replication 9.0.x*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="common-issues/">
  <strong>Common Issues</strong>
  <span>Frequently seen problems and resolution steps.</span>
</a>

<a class="kb-card" href="diagnostics/">
  <strong>Diagnostics</strong>
  <span>Log locations, diagnostic commands, and data collection.</span>
</a>

<a class="kb-card" href="escalation/">
  <strong>Escalation</strong>
  <span>When and how to escalate to VMware support.</span>
</a>

</div>

## In one picture

```d2
direction: down

protect_both_copies: "Protect both copies" {shape: rectangle}
save_the_error: "Save the error" {shape: rectangle}
find_the_cause: "Find the cause" {shape: rectangle}
contact_support_if_unsure: "Contact support if unsure" {shape: rectangle}

protect_both_copies -> save_the_error
save_the_error -> find_the_cause
find_the_cause -> contact_support_if_unsure
```


