---
tags:
  - powershell
  - security
description: "PowerShell hardening: Set-ExecutionPolicy AllSigned, ScriptBlock logging, module logging, AMSI integration, and PowerShell 7 constrained language mode..."
---
# PowerShell — Hardening

<div class="kb-summary">
PowerShell hardening: `Set-ExecutionPolicy AllSigned`, ScriptBlock logging, module logging, AMSI integration, and PowerShell 7 constrained language mode enforcement.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

---

```d2
direction: down

powershell_hardening_layers: "PowerShell Hardening Layers" {shape: rectangle}
audit_and_event_log: "Audit and Event Log" {shape: rectangle}
hardening_reference: "Hardening Reference" {shape: rectangle}

powershell_hardening_layers -> audit_and_event_log: hardens
audit_and_event_log -> hardening_reference: hardens
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## PowerShell Hardening Layers

```d2
direction: right

execPolicy: "Execution Policy\n(RemoteSigned / AllSigned" {shape: rectangle}
scriptSigning: "Script Signing\n(Set-AuthenticodeSignature" {shape: rectangle}
clm: "Constrained Language Mode\n(WDAC / AppLocker" {shape: rectangle}
jea: "JEA\n(Just Enough Administration" {shape: rectangle}
moduleAllow: "Module Allow-listing\n(WDAC approved modules" {shape: rectangle}
transcripts: "Transcript Logging\n(Start-Transcript → \\\\server\\pslogs" {shape: rectangle}
siem: "SIEM / Log Analysis\n(alert on suspicious blocks" {shape: rectangle}
scriptBlock: "Script Block Logging\n(Event ID 4104" {shape: rectangle}

execPolicy -> scriptSigning
scriptSigning -> clm
clm -> jea
jea -> moduleAllow
transcripts -> siem
scriptBlock -> siem
moduleAllow -> siem
```

## Audit and Event Log

```powershell
# Enable script block logging (logs all script blocks to the event log)
# PowerShell 7 policy key: HKLM:\SOFTWARE\Policies\Microsoft\PowerShellCore\ScriptBlockLogging
# (Windows PowerShell 5.1 uses HKLM:\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging)
# PowerShell 7 must have its event provider registered once: & "$PSHOME\RegisterManifest.ps1"
$regPath = 'HKLM:\SOFTWARE\Policies\Microsoft\PowerShellCore\ScriptBlockLogging'
New-Item -Path $regPath -Force | Out-Null
Set-ItemProperty -Path $regPath -Name EnableScriptBlockLogging -Value 1

# View PowerShell 7 script block events
# (Windows PowerShell 5.1 logs to 'Microsoft-Windows-PowerShell/Operational')
Get-WinEvent -LogName 'PowerShellCore/Operational' |
    Where-Object { $_.Id -eq 4104 } | Select-Object -First 20 TimeCreated, Message
```

## Hardening Reference

| Control | Recommendation |
|---|---|
| Execution policy | `RemoteSigned` minimum; `AllSigned` for production |
| Script signing | Sign all production scripts with a trusted cert |
| Language mode | Enable Constrained Language Mode via WDAC/AppLocker |
| Transcript logging | Enable system-wide; send logs to a central share |
| Script block logging | Enable event ID 4104 logging |
| Module allow-listing | Use WDAC to allow only approved modules |
| JEA | Constrain remote session cmdlets to the minimum required |

---

## See also

- [PowerShell — Authentication](../authentication/)
- [PowerShell — Access Control](../access-control/)
- [PowerShell — Encryption](../encryption/)
