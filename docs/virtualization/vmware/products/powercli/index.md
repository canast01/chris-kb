---
tags:
  - powercli
  - vmware
description: "How to use VCF PowerCLI safely to view and manage vSphere and related products."
---
# VMware PowerCLI

<div class="kb-summary">
How to use VCF PowerCLI safely to view and manage vSphere and related products.

*Applies to: VCF PowerCLI 9.1*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="architecture/">
  <strong>Architecture</strong>
  <span>How PowerCLI connects to vCenter/ESXi, module structure, credential handling, and integration points.</span>
</a>

<a class="kb-card" href="deploy/">
  <strong>Deploy</strong>
  <span>Installing PowerCLI, connecting to vCenter, service account setup, and multi-vCenter environments.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>Cmdlet reference, scripts library, health checks, procedures, lifecycle, and automation patterns.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Service account least privilege, credential storage, certificate validation, and connection hardening.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Connection errors, cmdlet failures, certificate issues, and API permission errors.</span>
</a>

</div>

## In one picture

```d2
direction: down

install: "Install" {shape: rectangle}
connect_safely: "Connect safely" {shape: rectangle}
read_first: "Read first" {shape: rectangle}
check_the_target: "Check the target" {shape: rectangle}
make_approved_changes: "Make approved changes" {shape: rectangle}

install -> connect_safely
connect_safely -> read_first
read_first -> check_the_target
check_the_target -> make_approved_changes
```

