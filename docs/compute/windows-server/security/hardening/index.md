---
tags:
  - windows
  - security
description: "Make Windows Server harder to attack: apply the Microsoft security baseline, remove SMBv1, require SMB signing, limit Remote Desktop, and keep useful logs."
---
# Windows Server — Hardening

<div class="kb-summary">
Start from the Microsoft baseline, then close the gaps that attackers use most.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
a: "Remove what you don't use"
b: "Apply the Microsoft baseline"
c: "Limit remote access"
d: "Turn on protection and logs"
e: "Check it often"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** local Administrator, and rights to change the Group Policy for these servers
- **Changes:** test on one server of each kind first, and keep a console session open. These settings can block old programs and remote access
- **Names:** replace anything in `<angle brackets>` with your own value

## Use the Microsoft Baseline

Microsoft publishes a tested set of security settings. Start there, not from a list on the internet.

=== "Windows Server 2025"

    1. Install the module:

        ```powershell
        Install-Module -Name Microsoft.OSConfig -Scope AllUsers -Repository PSGallery
        ```

    2. Apply the baseline for a domain member, and restart:

        ```powershell
        Set-OSConfigDesiredConfiguration -Scenario SecurityBaseline/WindowsServer/2025/MemberServer -Default
        ```

    3. Check the result:

        ```powershell
        Get-OSConfigDesiredConfiguration -Scenario SecurityBaseline/WindowsServer/2025/MemberServer | Format-Table Name, @{n='Status';e={$_.Compliance.Status}}, @{n='Reason';e={$_.Compliance.Reason}} -AutoSize -Wrap
        ```

    For other servers, use `WorkgroupMember` or `DomainController` instead of `MemberServer`.

=== "Windows Server 2019 and 2022"

    1. Download the [Security Compliance Toolkit](https://www.microsoft.com/en-us/download/details.aspx?id=55319), and the baseline for your version.
    2. Import its Group Policy objects.
    3. Link them to a test group of servers first.

Know this before you apply it:

- Local administrator passwords need at least 14 characters, and must be changed
- TLS 1.2 and SMB 3.0 become the lowest versions allowed
- You can't copy and paste files through Remote Desktop
- Don't set the same things in Group Policy as well. The two will fight
- Removing the baseline may not bring back your old settings, so take a backup

## Remove What You Don't Use

```powershell
Get-WindowsFeature | Where-Object Installed
Get-NetTCPConnection -State Listen | Sort-Object LocalPort | Select-Object LocalPort, OwningProcess
```

Remove roles nobody uses. If a server doesn't print, turn off the print service:

```powershell
Stop-Service Spooler
Set-Service Spooler -StartupType Disabled
```

## Remove SMBv1

SMBv1 is old and unsafe. New servers don't have it, but upgraded ones may.

1. See if anything still uses it:

    ```powershell
    Get-WindowsFeature FS-SMB1
    Set-SmbServerConfiguration -AuditSmb1Access $true
    Get-WinEvent -LogName Microsoft-Windows-SMBServer/Audit -MaxEvents 50
    ```

2. Leave the audit on for a few weeks. Replace or update the devices that show up.
3. Remove it, and restart:

    ```powershell
    Uninstall-WindowsFeature FS-SMB1
    ```

## Require SMB Signing

Signing stops an attacker from changing or relaying file traffic. Windows Server 2025 requires it for connections **from** the server, but not for connections **to** a file server. Require it there too:

```powershell
Set-SmbServerConfiguration -RequireSecuritySignature $true
Get-SmbServerConfiguration | Select-Object RequireSecuritySignature, EnableSMB1Protocol
```

Old devices that can't sign lose access. So does anyone who connects as a guest.

## Limit Remote Desktop

1. Allow it only from your admin network:

    ```powershell
    Set-NetFirewallRule -DisplayGroup "Remote Desktop" -RemoteAddress <admin-subnet>
    ```

2. Keep [Network Level Authentication](../authentication/index.md#remote-desktop) on.
3. Do the same for PowerShell remoting, on ports 5985 and 5986.

Changing the port number doesn't protect you. Scanners find it anyway.

!!! warning "Check your own address first"
    If your computer isn't in `<admin-subnet>`, you lock yourself out. Have the console ready.

## Antivirus

Microsoft Defender Antivirus is included. If you use another product, follow its vendor.

```powershell
Get-MpComputerStatus | Select-Object RealTimeProtectionEnabled, IsTamperProtected, AntivirusSignatureLastUpdated
Get-MpPreference | Select-Object ExclusionPath, ExclusionProcess
```

Check the exclusions. Defender already adds the right ones for many Windows roles. Each extra one is a place for malware to hide.

## Attack Surface Reduction Rules

These Defender rules block common tricks. Start in **audit** mode, which only writes to the log. This one covers a way for malware to stay on a server through WMI:

```powershell
Add-MpPreference -AttackSurfaceReductionRules_Ids e6db77e5-3df2-4cf1-b95a-636979351e5b -AttackSurfaceReductionRules_Actions AuditMode
Get-WinEvent -FilterHashtable @{LogName='Microsoft-Windows-Windows Defender/Operational'; Id=1122} -MaxEvents 20
```

If nothing you need shows up after a few weeks, run the first command again with `Enabled` to block it. Configuration Manager uses WMI a lot, so test for longer there. See [all the rules](https://learn.microsoft.com/en-us/defender-endpoint/attack-surface-reduction-rules-reference).

## Keep Useful Logs

```cmd
auditpol /get /category:*
wevtutil gl Security
```

- Set the audit policy through the baseline, so that every server logs the same things
- Make the Security log big enough to hold at least a few days
- Copy the logs to a central system. An attacker can clear the ones on the server

Event 1102 means that someone cleared the Security log. Always ask why.

## Protect Passwords

- [Windows LAPS](../access-control/index.md#local-administrator-passwords) for local administrators
- [Credential Guard](../authentication/index.md#credential-guard) and [LSA protection](../authentication/index.md#lsa-protection)
- [Managed service accounts](../authentication/index.md#service-accounts)

## Checklist

| Check | Good answer |
|---|---|
| Version | Still gets security updates |
| Baseline | Applied, and checked after each change |
| SMBv1 | Not installed |
| Remote Desktop | Only from the admin network |
| Firewall | On for all three profiles |
| Local passwords | Managed by Windows LAPS |
| Logs | Sent to a central system |
| Secure Boot | [New certificates installed](../../operations/common-issues/index.md#secure-boot-certificates-have-expired) |

## See also

- [Windows Server — Access Control](../access-control/index.md)
- [Windows Server — Encryption](../encryption/index.md)
- [Security baselines with OSConfig (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/security/osconfig/osconfig-how-to-configure-security-baselines)
