---
tags:
  - powershell
  - troubleshooting
description: "Fix PowerShell problems: scripts that do not run, remote sessions, modules and scheduled tasks."
---
# PowerShell — Troubleshooting

<div class="kb-summary">
A script doesn't run, or a remote session fails? Start here.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="common-issues/"><strong>Common Issues</strong><span>Scripts, remote sessions, modules and tasks.</span></a>
<a class="kb-card" href="diagnostics/"><strong>Diagnostics</strong><span>Read the error, and find where it comes from.</span></a>
<a class="kb-card" href="known-issues/"><strong>Known Issues</strong><span>Error messages with cause and fix.</span></a>
<a class="kb-card" href="escalation/"><strong>Escalation</strong><span>Who can help, and what to send.</span></a>
</div>

**First step:** read the whole error. In PowerShell 7, right after it happened:

```powershell
Get-Error
```
