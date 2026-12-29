---
tags:
  - windows
  - security
description: "How logins work on Windows Server: Kerberos and NTLM, Remote Desktop, service accounts, Credential Guard, LSA protection and the login events to watch."
---
# Windows Server — Authentication

<div class="kb-summary">
How people and services prove who they are, and how to protect their passwords.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
u: "User or service"
q: "Is a domain name used?" {shape: diamond}
k: "Kerberos"
n: "NTLM: older and weaker"
s: "Server"
u -> q
q -> k: "Yes, usually"
q -> n: "No, or an IP address"
k -> s
n -> s
```

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** local Administrator, and rights to change the Group Policy for these servers
- **Changes:** test every change here on one server first. A mistake can stop logins
- **Names:** replace anything in `<angle brackets>` with your own value

## Kerberos and NTLM

- **Kerberos** is the normal choice in a domain. Connect by server name, and keep the clocks within five minutes
- **NTLM** is the fallback. It's used with IP addresses and local accounts, for example. It's deprecated, and NTLMv1 is gone in Windows Server 2025

See which one your sessions use. Look for NTLM in the package name:

```powershell
Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4624} -MaxEvents 200 | Where-Object { $_.Message -match 'Package Name \(NTLM only\):\s+NTLM' } | Select-Object -First 10 TimeCreated, Message
```

Find and fix what uses NTLM before you block it. The settings are named **Network security: Restrict NTLM**, and they have audit modes.

## Remote Desktop

- Keep **Network Level Authentication** on. People then log in before they get a session
- Allow it only from your admin network. See [Limit Remote Desktop](../hardening/index.md#limit-remote-desktop)
- For access from outside, use a VPN or a Remote Desktop Gateway with a second factor

Check Network Level Authentication. `1` means it's on:

```powershell
(Get-CimInstance -Namespace root\cimv2\TerminalServices -ClassName Win32_TSGeneralSetting -Filter "TerminalName='RDP-Tcp'").UserAuthenticationRequired
```

## Service Accounts

Use the first one in this list that your application supports:

1. **Built-in accounts**, such as `NT SERVICE\<service>` or Network Service. There's no password to manage.
2. **Group managed service account (gMSA).** Active Directory changes its password by itself.
3. **A normal account.** Give it a long password and few rights, block it from logging in to the desktop, and plan its password changes.

After [the gMSA is created](../../active-directory/security/authentication.md), set it up on the server:

```powershell
Install-ADServiceAccount <gmsa-name>
Test-ADServiceAccount <gmsa-name>
```

The test should say `True`. In the service's settings, type the name as `<domain>\<gmsa-name>$` and leave the password empty.

## Credential Guard

Credential Guard keeps password hashes and Kerberos tickets where even an administrator can't read them. It's **on by default in Windows Server 2025**, on domain-joined servers that support it and aren't domain controllers.

```powershell
(Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard).SecurityServicesRunning
```

A `1` in the answer means that it's running.

It can break:

- Unconstrained Kerberos delegation
- Single sign-on with NTLMv1 or MS-CHAP, used by some Wi-Fi and VPN setups
- Hyper-V live migration that uses CredSSP. Use Kerberos constrained delegation instead

On older versions, turn it on with Group Policy, under **System > Device Guard > Turn On Virtualization Based Security**. Choose **without lock** at first, so you can still turn it off.

## LSA Protection

LSASS is the process that checks passwords. This setting stops other programs from reading its memory.

1. Test first. Some smart card drivers and password filters aren't signed the right way, and stop loading. In audit mode, they show up as events 3065 and 3066 in the CodeIntegrity log. See [Microsoft's steps](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection).
2. Turn it on, and restart:

    ```powershell
    Set-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Lsa' -Name RunAsPPL -Type DWord -Value 1
    ```

3. Look for event 12 from Wininit in the System log: `LSASS.exe was started as a protected process with level: 4`.

!!! warning "It can be hard to turn off"
    With Secure Boot on, the value `1` is also stored in the firmware. Deleting the registry value isn't enough then. You need a separate Microsoft tool.

## Login Events to Watch

They are all in the Security log:

| Event | Meaning |
|---|---|
| 4624 | Someone logged in |
| 4625 | A login failed. The status code says why |
| 4648 | Someone used another account's password |
| 4672 | An account with admin rights logged in |
| 4740 | An account was locked. This one is on the domain controller |

```powershell
Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4625; StartTime=(Get-Date).AddHours(-1)} | Group-Object { $_.Properties[5].Value } | Sort-Object Count -Descending | Select-Object Count, Name
```

This counts failed logins by account name.

## See also

- [Windows Server — Access Control](../access-control/index.md)
- [Active Directory — Authentication](../../active-directory/security/authentication.md)
- [Credential Guard (microsoft.com)](https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/)
