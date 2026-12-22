---
tags:
  - powershell
  - security
description: "PowerShell access control: execution policy enforcement, JEA (Just Enough Administration) configuration, module signing requirements, and constrained..."
---
# PowerShell — Access Control

<div class="kb-summary">
PowerShell access control: execution policy enforcement, JEA (Just Enough Administration) configuration, module signing requirements, and constrained language mode.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

---

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## PowerShell Access Control Architecture

```d2
direction: down

u: "User" {shape: rectangle}
e: "JEA endpoint on the server" {shape: rectangle}
s: "Session configuration (.pssc)\nwhich groups get which role" {shape: rectangle}
r: "Role capability (.psrc)\nwhich commands are allowed" {shape: rectangle}
v: "Commands run as a virtual\nor group managed account" {shape: rectangle}
t: "Transcript\nrecord of what was run" {shape: rectangle}

u -> e: "Enter-PSSession"
e -> s
s -> r
r -> v
v -> t
```

## Least Privilege Reference

| Principle | Implementation |
|---|---|
| Use `RemoteSigned` execution policy | Prevent unsigned remote scripts |
| Run scripts as a service account | Not as a local admin or domain admin |
| Use JEA for constrained remoting | Limit cmdlets available in remote sessions |
| Audit with `Start-Transcript` | Log all script activity |
| Check group membership in scripts | Enforce RBAC in code |

---

## See also

- [PowerShell — Authentication](../authentication/)
- [PowerShell — Hardening](../hardening/)
- [PowerShell — Encryption](../encryption/)
