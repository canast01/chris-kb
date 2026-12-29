---
tags:
  - powershell
  - security
description: "Make PowerShell harder to misuse: keep it updated, log what runs, remove version 2.0, limit remoting, and allow only approved scripts."
---
# PowerShell — Hardening

<div class="kb-summary">
Make PowerShell harder to misuse, step by step.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: down
a: "Update it"
b: "Log what runs"
c: "Limit who connects"
d: "Allow only approved scripts"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** an administrator, and someone who manages Group Policy
- **Changes:** test on a test server first. Get approval, and agree on a time, before you change production. Start with a few test servers
- **Names:** replace anything in `<angle_brackets>` with your own value

Don't try to remove or block PowerShell. Windows and your admins need it. Make it visible and limited instead.

## Keep It Updated

- PowerShell 7 isn't part of Windows. Check that something updates it. See [Install & Upgrade](../../operations/install-upgrade/index.md)
- Remove versions that get no more fixes: 7.5 and older
- Update modules too, after a test

## Remove Version 2.0

Windows PowerShell 2.0 doesn't write the logs below. An attacker can use it to hide. Windows Server 2025 no longer has it since September 2025. On older servers:

```powershell
Get-WindowsFeature -Name PowerShell-V2
Uninstall-WindowsFeature -Name PowerShell-V2 -WhatIf
```

Check that no old program needs it. Then run the second line without `-WhatIf`.

## Log What Runs

Turn these on with Group Policy:

| Setting | What it writes |
|---|---|
| Script Block Logging | The code that runs, as event 4104 |
| Transcription | Input and output, as text files |
| Module Logging | Commands with their parameters. This can be a lot |

The two versions have **separate** settings and logs. Set both:

| | Windows PowerShell 5.1 | PowerShell 7 |
|---|---|---|
| Group Policy | Administrative Templates → Windows Components → Windows PowerShell | Administrative Templates → PowerShell Core |
| Event log | `Microsoft-Windows-PowerShell/Operational` | `PowerShellCore/Operational` |

For version 7, first install its policy files. PowerShell's own folder has a script for this: `InstallPSCorePolicyDefinitions.ps1`. Run it on the computer where you edit Group Policy. If you use a central store, copy the files there. Also register its event log on each server:

```powershell
& "$PSHOME\RegisterManifest.ps1"
```

Look at the last events:

```powershell
Get-WinEvent -FilterHashtable @{ LogName = 'PowerShellCore/Operational'; Id = 4104 } -MaxEvents 5
```

- Make the event log bigger, or old events are gone after a few hours
- Send the events to a central log server. An attacker with administrator rights can delete the local ones
- The logs can hold passwords. See [Encryption](../encryption/index.md#logs-and-transcripts)

## Limit Remoting

- Allow ports 5985 and 5986 only from your management network
- Turn off `Basic`, and don't use CredSSP
- Keep `TrustedHosts` empty
- Give the helpdesk [only a few commands](../access-control/index.md#give-only-a-few-commands)

```powershell
Get-ChildItem -Path WSMan:\localhost\Service\Auth
Get-NetFirewallRule -Name 'WINRM-HTTP-In-TCP*' | Get-NetFirewallAddressFilter
```

## The Execution Policy

| Policy | Effect |
|---|---|
| `RemoteSigned` | Scripts from the internet need a signature. Good for most servers |
| `AllSigned` | Every script needs a signature, also your own |
| `Bypass` and `Unrestricted` | Everything runs. Don't use them as a fixed setting |

Set it in Group Policy, so that it's the same everywhere.

**Microsoft says that this isn't a security border.** Anyone can go around it, for example by pasting the text. It helps against mistakes only.

## Allow Only Approved Scripts

This is the strong protection. With **App Control for Business** (or AppLocker), Windows decides which programs and scripts may run. PowerShell notices this. Scripts that aren't approved then run in a limited mode, `ConstrainedLanguage`, without access to most of .NET and Windows.

1. Sign your own scripts. See [Sign a Script](../../operations/procedures/index.md#sign-a-script)
2. Start in **audit mode**: Windows only writes down what it would have blocked
3. Read these logs for some weeks, and add what's missing
4. Turn it on for a few servers, then for more

Check the mode:

```powershell
$ExecutionContext.SessionState.LanguageMode
```

Setting this mode yourself in a session isn't a protection. Only the policy is.

## Verify

- An event 4104 appears after you run something, in **both** versions
- The event also reaches the central log server
- A computer outside the management network can't reach port 5985
- `Get-ExecutionPolicy -List` shows the value from Group Policy

## See also

- [Access control](../access-control/index.md)
- [Microsoft: use App Control with PowerShell](https://learn.microsoft.com/en-us/powershell/scripting/security/app-control/application-control)
- [Microsoft: remoting security](https://learn.microsoft.com/en-us/powershell/scripting/security/remoting/winrm-security)
