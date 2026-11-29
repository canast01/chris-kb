---
tags:
  - powershell
  - faq
  - operations
description: "Common questions about PowerShell operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# PowerShell — Frequently Asked Questions

*Applies to: Windows PowerShell 5.1 · PowerShell 7.6 (LTS) and 7.7*

<div class="kb-summary">
Common questions about PowerShell operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![PowerShell — Frequently Asked Questions](../../../assets/automation-powershell-operations-faq.svg)

## General

**Q: What version of PowerShell is recommended for enterprise use?**
A: PowerShell 7.6 LTS (latest patch 7.6.10, supported to 2028-11-14) is the current Long Term Servicing release; 7.7 (released 2026-11-10) is the newest Stable release. PowerShell 7.4 LTS and 7.5 reached end of support on 2026-11-10 ([lifecycle](https://learn.microsoft.com/en-us/powershell/scripting/install/powershell-support-lifecycle)). Windows PowerShell 5.1 is still needed for modules that don't load in PowerShell 7 (for example `PSScheduledJob`); many others, including ActiveDirectory, work in PowerShell 7 natively or through the Windows PowerShell Compatibility feature ([module compatibility](https://learn.microsoft.com/en-us/powershell/scripting/whats-new/migrating-from-windows-powershell-51-to-powershell-7)). Run `$PSVersionTable` to check.

**Q: How do I check the current PowerShell version?**
A: `$PSVersionTable.PSVersion`

## Configuration

**Q: What is the default execution policy and when should it be changed?**
A: On Windows, if no policy is set in any scope the effective policy is `Restricted` on Windows clients (no scripts run) and `RemoteSigned` on Windows Server; on Linux and macOS the policy is always `Unrestricted` and can't be changed ([about_Execution_Policies](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies)). Set `RemoteSigned` for enterprise use: `Set-ExecutionPolicy RemoteSigned -Scope LocalMachine`. Never set `Unrestricted` in production.

**Q: How do I enable PowerShell remoting for remote management?**
A: Run `Enable-PSRemoting -Force` on the target. Ensure WinRM service is running. For non-domain environments, add the host to TrustedHosts: `Set-Item WSMan:\localhost\Client\TrustedHosts -Value 'hostname'`.

## Operations

**Q: How do I upgrade PowerShell across many hosts without disruption?**
A: Deploy via SCCM/Intune or DSC. Test on a pilot group first. PowerShell 7 installs side-by-side with 5.1 — no conflict. For modules, use `Install-Module -Scope AllUsers` for a system-wide install.

**Q: What is the correct procedure to add a new PowerShell module to all hosts?**
A: Publish to an internal PSRepository (`Register-PSRepository`), then deploy via DSC or a scheduled task running `Install-Module -Name ModuleName -Repository InternalRepo -Force`.

## Troubleshooting

**Q: Script shows 'WARNING: The names of some imported commands... include unapproved verbs'. What does it mean?**
A: A module exports functions that don't follow Verb-Noun naming (e.g., `Load-Config` instead of `Import-Config`). It's cosmetic; use `-DisableNameChecking` on `Import-Module` to suppress it.

**Q: Script runs slowly on remote hosts — where do I start?**
A: Check if implicit remoting is serializing objects unnecessarily. Use `Invoke-Command` with `ThrottleLimit` tuning. Enable JEA for constrained endpoints. Profile with `Measure-Command`.

## Backup and Recovery

**Q: How often should I back up PowerShell scripts and modules?**
A: Store all scripts in Git. For DSC configurations, version-control the `.ps1` and compiled `.mof` files. Module versions should be pinned in a `requirements.psd1`.

**Q: Can I restore a deleted function from a module without full repo restore?**
A: Yes — `git log -p -- path/to/module.psm1` shows deleted function history. Use `git show <hash>:path/to/module.psm1` to recover a specific version.

## See Also

- [PowerShell Operations](index.md)
- [PowerShell Troubleshooting](../../troubleshooting//)
