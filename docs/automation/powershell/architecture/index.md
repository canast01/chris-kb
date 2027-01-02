---
tags:
  - architecture
  - powershell
description: "How PowerShell is built, and the difference between Windows PowerShell 5.1 and PowerShell 7."
---
# PowerShell — Architecture

<div class="kb-summary">
How PowerShell is built, and which of its two kinds you have.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Commands, objects, modules and remote sessions.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>VMware, Windows services, disks and event logs.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Names, errors, logs and tests for your scripts.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>Which ports remote sessions need.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
y: "Your computer"
w: "Windows server"
l: "Linux server"
y -> w: "WinRM:\n5985, 5986"
y -> l: "SSH: 22"
```


## Two Kinds of PowerShell

| | Windows PowerShell | PowerShell 7 |
|---|---|---|
| Program | `powershell.exe` | `pwsh` |
| Version | 5.1, part of Windows | 7.6 (LTS) and 7.7, you install it |
| Runs on | Windows | Windows, Linux, macOS |
| Built on | .NET Framework 4 | .NET 10 (7.6) or .NET 11 (7.7) |
| Gets | Only fixes | New features |

Both can be on the same server. Some old modules only work in 5.1. To see yours, type `$PSVersionTable`.
