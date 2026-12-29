---
tags:
  - windows
  - operations
description: "Known changes and dated issues for Windows Server 2019, 2022 and 2025: Secure Boot certificates, end of support, removed features and new defaults."
---
# Windows Server — Known Issues

<div class="kb-summary">
Dated changes in Windows Server that can break something, and what to do about each one.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: right
a: "Read the list"
b: "Find the servers it affects"
c: "Test the fix"
d: "Plan the change"
a -> b -> c -> d
```

This page is about **known changes**. If a server has a problem right now, start with [Common issues](../../troubleshooting/common-issues/index.md).

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.


## Before you begin

- **Access:** administrator on the servers you check
- **Changes:** the checks here only read
- **Dates:** checked on 29 December 2026. Look at [Windows release health](https://learn.microsoft.com/en-us/windows/release-health/) for newer problems

## Secure Boot Certificates Have Expired

The Secure Boot certificates from 2011 expired during 2026. A server with the old ones **still starts and still gets normal updates**. But it can't get new protection for the earliest part of startup.

Servers don't all get the new 2023 certificates by themselves, so check each one that uses Secure Boot:

```powershell
Confirm-SecureBootUEFI
$k = 'HKLM:\SYSTEM\CurrentControlSet\Control\SecureBoot'
Get-ItemProperty $k, "$k\Servicing" -ErrorAction SilentlyContinue | Format-List UEFICA2023Status, UEFICA2023Error
```

- `Updated` means it's done
- Any other value, or no value in either place, means there is still work to do
- A value in `UEFICA2023Error` means that an attempt failed

The System log says more:

| Event | Meaning | What to do |
|---|---|---|
| 1808 | Success | Nothing |
| 1800 | A restart is needed | Restart in a change window |
| 1801 | Not finished | Restart, then check again |
| 1803 | A key is missing | Ask the hardware maker for a firmware update |
| 1795 | Firmware error | Update the firmware |

!!! warning "Have the BitLocker recovery password ready"
    A change to Secure Boot or the firmware can make BitLocker ask for it at the next start.

## Support End Dates

| Version | Normal support | Security updates end |
|---|---|---|
| Windows Server 2016 | Ended | **12 January 2027** |
| Windows Server 2019 | Ended | 9 January 2029 |
| Windows Server 2022 | Ended 13 October 2026 | 14 October 2031 |
| Windows Server 2025 | Until 13 November 2029 | 14 November 2034 |

See [Install & Upgrade](../install-upgrade/index.md) to move off an old version.

## Changed in Windows Server 2025

| Change | What can break |
|---|---|
| TLS 1.0 and 1.1 are off by default | Old programs and devices |
| NTLMv1 is removed | Old devices and programs that log in with it |
| SMB signing is required for connections **from** the server | Storage and devices that can't sign, and guest access |
| PowerShell 2.0 is removed | Scripts that ask for `-Version 2` |
| The SMTP server feature is removed | Programs that send mail through the local server |
| WMIC is now an optional feature | Scripts that call `wmic` |
| Credential Guard is on by default on servers that support it | Unconstrained delegation, and Hyper-V live migration that uses CredSSP |

## On Its Way Out

- **WSUS** gets no new features. It still works, and is supported, for the life of Windows Server 2025. The Windows Server 2028 preview removes it, so plan a replacement
- **NTLM** and **VBScript** are deprecated. Don't build anything new on them
- **SMBv1** is off by default, and the Windows Server 2028 preview removes it

## See also

- [Windows Server — Common issues](../../troubleshooting/common-issues/index.md)
- [Windows Server — Hardening](../../security/hardening/index.md)
- [Removed and deprecated features (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/get-started/removed-deprecated-features-windows-server)
- [Secure Boot certificate problems (microsoft.com)](https://learn.microsoft.com/en-us/troubleshoot/windows-server/windows-security/troubleshoot-windows-server-secure-boot-certificate-update-issues)
