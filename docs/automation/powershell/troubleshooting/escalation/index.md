---
tags:
  - powershell
  - troubleshooting
description: "Who can help with a PowerShell problem: the author of the module, the PowerShell project or Microsoft support, and what to give them."
---
# PowerShell — Escalation

<div class="kb-summary">
Who can help, and what they need from you.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "Where does\nit fail?" {shape: diamond}
m: "In a module:\nits author"
p: "In PowerShell 7:\nGitHub"
w: "In Windows, WinRM\nor 5.1: Microsoft"
q -> m
q -> p
q -> w
```
## Before you begin

- **Try it without your script.** Which one command shows the error?
- **Try it with** `pwsh -NoProfile`. Does it work now? Then your profile is the cause
- **Did it work with the older version of the module?** Write down both versions

!!! danger "Logs can contain secrets"
    Logs, dumps and transcripts can hold passwords, keys and customer data. Ask your security team what you may send. Use only the upload of the case, never email or chat. Was a password sent by mistake? Tell the security team at once, and change the password.

## 1. Don't Make It Worse

| Don't | Do |
|---|---|
| `winrm quickconfig` on production, just to try | It changes the service, the listener and the firewall. Look first: `winrm enumerate winrm/config/listener` |
| `Set-ExecutionPolicy Unrestricted` | Sign the script, or use `RemoteSigned` |
| `TrustedHosts` with `*` | Use Kerberos, or HTTPS |
| Update all modules | Go back to the version that worked: `Install-Module <name> -RequiredVersion <version>` |

## 2. Collect

```powershell
$d = 'C:\temp\case'; New-Item -ItemType Directory $d -Force | Out-Null
$PSVersionTable | Out-File "$d\version.txt"
Get-Module | Select-Object Name, Version, Path | Out-File "$d\modules.txt"
$Error | Select-Object -First 5 | Format-List * -Force | Out-File "$d\errors.txt"
# Only for connection problems
winrm enumerate winrm/config/listener | Out-File "$d\listener.txt"
wevtutil epl Microsoft-Windows-WinRM/Operational "$d\winrm.evtx"
```

**The best help is the smallest script that shows the error.** Without your server names, and without passwords.

## 3. Ask the Right People

| Problem | Where |
|---|---|
| A module of a manufacturer, such as PowerCLI | the support of the manufacturer |
| A free module | its project. `(Find-Module <name>).ProjectUri` shows where |
| PowerShell 7 itself | [GitHub](https://github.com/PowerShell/PowerShell/issues). Search first. **Everyone can read it** |
| Windows PowerShell 5.1, WinRM, or you need an answer soon | Microsoft support, at [engagecenter.microsoft.com](https://engagecenter.microsoft.com/) |

On GitHub nobody has to answer. Is production down? Then open a case with Microsoft, as on [this page](../../../../compute/windows-server/troubleshooting/escalation/index.md#3-open-the-case).

## Verify resolution

- [ ] The smallest script works, and so does the real one
- [ ] The version that works is written down in the script: `#Requires -Modules`
- [ ] Workarounds have a date when somebody checks them again

## See also

- [PowerShell — Diagnostics](../diagnostics/index.md)
- [PowerShell — Common Issues](../common-issues/index.md)
