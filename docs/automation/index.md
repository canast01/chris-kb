---
tags:
  - automation
description: "Automation overview: which tool for which job, with Ansible, Terraform, PowerShell, Python and GitHub Actions."
---
# Automation

<div class="kb-summary">
Let a tool do the work that you would otherwise repeat by hand.

*Applies to: Ansible, Terraform, PowerShell, Python and GitHub Actions*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="ansible/">
  <strong>Ansible</strong>
  <span>Set up many servers and devices the same way.</span>
</a>

<a class="kb-card" href="terraform/">
  <strong>Terraform</strong>
  <span>Create and change cloud and virtual infrastructure.</span>
</a>

<a class="kb-card" href="powershell/">
  <strong>PowerShell</strong>
  <span>Windows, VMware and Microsoft 365.</span>
</a>

<a class="kb-card" href="python/">
  <strong>Python</strong>
  <span>APIs, reports and your own tools.</span>
</a>

<a class="kb-card" href="github-actions/">
  <strong>GitHub Actions</strong>
  <span>Start tests and changes from Git.</span>
</a>

</div>

## Which tool?

| You want to | Use |
|---|---|
| Create networks, VMs or cloud services | Terraform |
| Set up what runs **inside** the servers | Ansible |
| Look after Windows, Active Directory or vSphere | PowerShell |
| Connect two systems, or build a report | Python |
| Start any of these after a change in Git | GitHub Actions |

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
g: "Change in Git"
r: "Review by\na second person"
c: "GitHub Actions\ntests and starts it"
t: "Terraform\nbuilds"
a: "Ansible\nsets up"
g -> r -> c
c -> t -> a
```

## Before you run it for real

1. Look first: `terraform plan`, `ansible-playbook --check --diff`, or `-WhatIf` in PowerShell. Not every module or command supports it.
2. Start with **one** test system, then a few, then all.
3. Keep passwords out of the code and out of Git.
4. Know the way back before you start.
