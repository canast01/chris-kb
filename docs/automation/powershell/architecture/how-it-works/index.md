---
tags:
  - architecture
  - powershell
description: "PowerShell is a cross-platform task automation shell built on .NET. This page covers the execution engine, pipeline model, remoting, module system, and..."
---
# PowerShell — How It Works

<div class="kb-summary">
PowerShell is a cross-platform task automation shell built on .NET. This page covers the execution engine, pipeline model, remoting, module system, and runspace architecture.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

---

## PowerShell Core vs Windows PowerShell

| Attribute | Windows PowerShell | PowerShell Core / PowerShell 7+ |
|---|---|---|
| Runtime | .NET Framework 4.x | .NET 10 (7.6 LTS) / .NET 11 (7.7) — cross-platform |
| Platforms | Windows only | Windows, Linux, macOS |
| Version | 5.1 (Windows component; deprecated beginning Windows Server 2028 preview) | 7.6 LTS / 7.7 (active development) |
| Module support | Full Windows module library | Some Windows-only modules unavailable |
| Remoting | WinRM only | WinRM + SSH |
| Release cadence | Security patches only | Active feature releases |
| `$PSVersionTable.PSEdition` | `Desktop` | `Core` |

Always target PowerShell 7 for new automation unless a dependency is hard-bound to Desktop edition.

---

## Execution Engine

The PowerShell execution engine processes input through the **parser** → **AST (Abstract Syntax Tree)** → **runtime** against the active **runspace**.

```d2
direction: right

B: "B" {shape: rectangle}
C: "AST\nAbstract Syntax Tree" {shape: rectangle}
D: "Binder\nType resolution" {shape: rectangle}
E: "Compiled Script Block" {shape: rectangle}
F: "F" {shape: rectangle}
G: "Command Discovery\nAlias → Function → Cmdlet → Native" {shape: rectangle}
H: "Parameter Binding" {shape: rectangle}
I: "Pipeline Processor" {shape: rectangle}
J: "Output / Objects" {shape: rectangle}
K: "stdout / next cmdlet / \$null" {shape: rectangle}
L: "Error Stream\n\$Error / Write-Error" {shape: rectangle}
A: "Input · stdin / script / command" {shape: rectangle}

B -> C
C -> D
D -> E
F -> G
G -> H
H -> I
I -> J
J -> K
I -> L
```

---

## Module System

A module is a directory containing a manifest (`.psd1`) and script files (`.psm1`) or binary DLLs.

![PowerShell — How It Works — Diagram](../../../../assets/automation-powershell-architecture-how-it-works-diagram.svg)

```powershell
Install-Module -Name PSFramework -Scope CurrentUser -Repository PSGallery
Import-Module MyModule -RequiredVersion 2.3.1
Get-Module MyModule | Select-Object -ExpandProperty ExportedFunctions
```

---

## Runspace Model

A runspace is an isolated instance of the PowerShell execution environment. For parallelism, multiple runspaces can be managed via runspace pools.

```powershell
$pool = [RunspaceFactory]::CreateRunspacePool(1, 8)
$pool.Open()

$jobs = foreach ($server in $servers) {
    $ps = [PowerShell]::Create()
    $ps.RunspacePool = $pool
    [void]$ps.AddScript({
        param($s)
        Test-Connection -ComputerName $s -Count 1 -Quiet
    }).AddArgument($server)

    [PSCustomObject]@{
        Server     = $server
        PowerShell = $ps
        Handle     = $ps.BeginInvoke()
    }
}

$results = foreach ($job in $jobs) {
    [PSCustomObject]@{
        Server = $job.Server
        Online = $job.PowerShell.EndInvoke($job.Handle)[0]
    }
    $job.PowerShell.Dispose()
}

$pool.Close(); $pool.Dispose()
```

PowerShell 7 also exposes `ForEach-Object -Parallel` for moderate parallelism:

```powershell
$servers | ForEach-Object -Parallel {
    Test-Connection -ComputerName $_ -Count 1 -Quiet
} -ThrottleLimit 10
```

---

## Key Automatic Variables

| Variable | Description |
|---|---|
| `$_` / `$PSItem` | Current pipeline object |
| `$PSVersionTable` | Runtime version information |
| `$Error` | Array of recent error records (newest at index 0) |
| `$LASTEXITCODE` | Exit code of the last native command |
| `$PSCommandPath` | Full path of the running script file |
| `$PSScriptRoot` | Directory containing the running script |
| `$env:PSModulePath` | Module search paths |
| `$ErrorActionPreference` | Default action on non-terminating errors |

---

## See also

- [Powershell — Design Standards](../design-standards/)
- [Powershell — Integrations](../integrations/)
- [Powershell — Deploy](../../deploy/)
