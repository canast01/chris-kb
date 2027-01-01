---
tags:
  - architecture
  - powershell
description: "Cross-platform automation shell on .NET; execution engine processes input through parser → AST → runspace → pipeline; remoting via WinRM (5985/5986) or SSH."
---
# PowerShell — Architecture

<div class="kb-summary">
Cross-platform automation shell on .NET; execution engine processes input through parser → AST → runspace → pipeline; remoting via WinRM (5985/5986) or SSH; module system with PSGallery distribution; runspace pools for parallelism.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

![PowerShell — Architecture — Diagram](../../../assets/automation-powershell-architecture-diagram.svg)
![PowerShell Architecture](../../../assets/powershell-architecture-overview.svg)

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Execution engine, pipeline, remoting (WinRM/SSH), module system, and runspace model.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Integration with other platforms and external systems.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Sizing guidelines, design standards, and best practices.</span>
</a>

</div>

## PowerShell Core vs Windows PowerShell

| Attribute | Windows PowerShell | PowerShell 7+ |
|---|---|---|
| Runtime | .NET Framework 4.x | .NET 10 (7.6 LTS) / .NET 11 (7.7) — cross-platform |
| Platforms | Windows only | Windows, Linux, macOS |
| Version | 5.1 (Windows component; deprecated beginning Windows Server 2028 preview) | 7.6 LTS / 7.7 (active development) |
| Remoting | WinRM only | WinRM + SSH |
| Release cadence | Security patches only | Active feature releases |

## Execution Engine

