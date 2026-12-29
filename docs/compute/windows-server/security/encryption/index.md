---
tags:
  - windows
  - security
description: "Encrypt Windows Server disks with BitLocker, file shares with SMB encryption, and connections with TLS, and keep the recovery passwords safe."
---
# Windows Server — Encryption

<div class="kb-summary">
Encrypt disks, file shares and connections, without locking yourself out.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: right
a: "Data on disk"
b: "File shares"
c: "Web and app traffic"
x: "BitLocker"
y: "SMB encryption"
z: "TLS"
a -> x
b -> y
c -> z
```

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** local Administrator
- **Changes:** get approval and a recent backup first. Some steps restart the server or can stop old clients
- **Names:** replace anything in `<angle brackets>` with your own value

## Encrypt Disks with BitLocker

BitLocker protects the data if someone steals a disk or a server. It doesn't protect against someone who is logged in.

1. Install it, and restart:

    ```powershell
    Install-WindowsFeature BitLocker -IncludeManagementTools -Restart
    ```

2. Check that the server has a working TPM. A virtual machine needs a virtual one:

    ```powershell
    Get-Tpm | Select-Object TpmPresent, TpmReady
    ```

3. Add a recovery password **first**, and save it away from the server:

    ```powershell
    Add-BitLockerKeyProtector -MountPoint C: -RecoveryPasswordProtector
    (Get-BitLockerVolume C:).KeyProtector | Format-List KeyProtectorId, KeyProtectorType, RecoveryPassword
    ```

4. In a domain, also save it in Active Directory. Your domain must be set up for this:

    ```powershell
    Backup-BitLockerKeyProtector -MountPoint C: -KeyProtectorId '<key-protector-id>'
    ```

5. Turn it on:

    ```powershell
    Enable-BitLocker -MountPoint C: -TpmProtector
    ```

6. Restart if it asks, then watch the progress:

    ```powershell
    Get-BitLockerVolume | Select-Object MountPoint, VolumeStatus, EncryptionPercentage, ProtectionStatus
    ```

!!! danger "No recovery password, no data"
    If the TPM or the firmware changes, Windows asks for the 48-digit recovery password. Without it, the data is gone. Check that you can find it before you turn BitLocker on.

### Before a Firmware Update

Pause BitLocker for one restart, so that it doesn't ask for the recovery password:

```powershell
Suspend-BitLocker -MountPoint C: -RebootCount 1
```

### Servers That Need a PIN

With a start-up PIN, someone must type it after every restart. **Network Unlock** can do that on your own wired network. It needs a separate server with Windows Deployment Services, a certificate and Group Policy. Follow [Microsoft's guide](https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/network-unlock).

## Encrypt File Shares

SMB encryption protects files while they cross the network. Turn it on for one share:

```powershell
Set-SmbShare -Name <share> -EncryptData $true
Get-SmbShare | Select-Object Name, EncryptData
```

Clients that can't use SMB 3 can no longer open that share. See what your clients use first:

```powershell
Get-SmbSession | Select-Object ClientComputerName, ClientUserName, Dialect
```

SMB **signing** is different. It proves that nobody changed the data, but doesn't hide it. See [Require SMB signing](../hardening/index.md#require-smb-signing).

## Use Only Modern TLS

| Version | Windows Server 2019 | 2022 | 2025 |
|---|---|---|---|
| TLS 1.0 and 1.1 | On | On | **Off** |
| TLS 1.2 | On | On | On |
| TLS 1.3 | Not available | On | On |

These are the defaults. They apply to programs that use the TLS built in to Windows, such as IIS and Remote Desktop. Java, OpenSSL and some other programs have their own settings.

To turn off TLS 1.0 and 1.1 on 2019 and 2022:

1. Find out what still uses them. Ask the vendors, and test.
2. Save the current settings:

    ```cmd
    reg export "HKLM\SYSTEM\CurrentControlSet\Control\SecurityProviders\SCHANNEL" C:\Temp\schannel.reg
    ```

3. Turn them off, and restart:

    ```powershell
    $base = 'HKLM:\SYSTEM\CurrentControlSet\Control\SecurityProviders\SCHANNEL\Protocols'
    foreach ($v in 'TLS 1.0', 'TLS 1.1') {
        foreach ($side in 'Server', 'Client') {
            New-Item "$base\$v\$side" -Force | Out-Null
            New-ItemProperty "$base\$v\$side" -Name Enabled -PropertyType DWord -Value 0 -Force | Out-Null
        }
    }
    ```

4. Test every application. To go back, set `Enabled` to `1` and restart.

An empty `Protocols` key is normal. It means that Windows uses the defaults.

## Certificates

- Get them from your own or a public certificate authority. Don't use self-signed ones for real services
- Import them so that the private key can't be exported. See [Install a certificate](../../operations/procedures/index.md#install-a-certificate)
- Find the ones that end soon with this [script](../../operations/scripts/index.md#certificates-that-expire-soon)
- The **Secure Boot** certificates are separate. The old ones [expired in 2026](../../operations/common-issues/index.md#secure-boot-certificates-have-expired)

## Verify

```powershell
Get-BitLockerVolume | Select-Object MountPoint, VolumeStatus, ProtectionStatus
Get-SmbShare | Select-Object Name, EncryptData
```

`ProtectionStatus` should be `On`. If it's `Off` on an encrypted drive, BitLocker is paused, so the data isn't protected.

## See also

- [Windows Server — Hardening](../hardening/index.md)
- [Windows Server — Backup and Restore](../../operations/backup-restore/index.md)
- [TLS registry settings (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/security/tls/tls-registry-settings)
- [BitLocker on servers (microsoft.com)](https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/install-server)
