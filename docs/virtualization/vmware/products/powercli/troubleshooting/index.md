---
tags:
  - powercli
  - troubleshooting
  - vmware
search:
  boost: 1.5
description: "How to check PowerCLI errors safely and contact Broadcom Support."
---
# PowerCLI — Troubleshooting

<div class="kb-summary">
How to check PowerCLI errors safely and contact Broadcom Support.

*Applies to: VCF PowerCLI 9.1*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="common-issues/">
  <strong>Common Issues</strong>
  <span>Connection failures, certificate errors, module not found, cmdlet parameter errors, and session timeouts.</span>
</a>

<a class="kb-card" href="diagnostics/">
  <strong>Diagnostics</strong>
  <span>Versions, full errors, safe tests and support data.</span>
</a>

<a class="kb-card" href="escalation/">
  <strong>Escalation</strong>
  <span>What to collect and protect before you contact Broadcom.</span>
</a>

</div>

## In one picture

```d2
direction: down

save_the_error: "Save the error" {shape: rectangle}
test_read_only: "Test read-only" {shape: rectangle}
find_the_cause: "Find the cause" {shape: rectangle}
contact_support_if_needed: "Contact support if needed" {shape: rectangle}

save_the_error -> test_read_only
test_read_only -> find_the_cause
find_the_cause -> contact_support_if_needed
```


