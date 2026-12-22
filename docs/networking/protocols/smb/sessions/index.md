---
tags:
  - networking
description: "SMB sessions on Windows: who is connected, open files, closing them safely, signing, encryption, version 1, and several network paths."
---
# SMB Sessions

<div class="kb-summary">
See who is connected, with which version, and which files are open. Only close a file or a session after you've asked the user, because unsaved work is lost.

*Applies to: Windows Server 2019 to 2025 · Windows 10 and 11*
</div>

```d2
direction: right

c: "Connection\nclient and server, version"
s: "Session\none signed-in user"
t: "Share\nopened in the session"
f: "Open files\nand locks"

c -> s -> t -> f
```

## Who is connected?

```powershell
# On the server
Get-SmbSession | Select-Object ClientComputerName, ClientUserName, Dialect, NumOpens, SecondsIdle
Get-SmbOpenFile | Select-Object FileId, ClientUserName, ClientComputerName, Path

# On the client
Get-SmbConnection | Select-Object ServerName, ShareName, Dialect, Signed, Encrypted
```

On Linux with Samba, use `sudo smbstatus`.

## A file is locked

```powershell
# 1. Who has it open?
Get-SmbOpenFile | Where-Object Path -like "*budget.xlsx" | Select-Object FileId, ClientUserName, ClientComputerName, Path

# 2. Ask the user to close it. Only if that isn't possible:
Close-SmbOpenFile -FileId <id>
```

!!! danger "Closing loses unsaved work"
    The program on the client doesn't notice that the file is closed. Unsaved changes are lost, and database files can be damaged. Never run `net session /delete` without a computer name: it disconnects **everybody**.

An idle session is closed by itself after 15 minutes without open files. That isn't an error, and Windows connects again as soon as the user needs it.

## Signing

Signing makes sure that nobody changes the data on the way or passes on a sign-in.

```powershell
Get-SmbServerConfiguration | Select-Object RequireSecuritySignature, EncryptData, RejectUnencryptedAccess
Get-SmbClientConfiguration | Select-Object RequireSecuritySignature

# Require it
Set-SmbServerConfiguration -RequireSecuritySignature $true
Set-SmbClientConfiguration -RequireSecuritySignature $true
```

For many computers, use the Group Policy **Microsoft network server** and **client: Digitally sign communications (always)**. From version 2 on, only "always" matters. The setting `EnableSecuritySignature` has no effect there.

If a device can't sign, update it or turn on signing there. Turning the requirement off opens your Windows systems to attacks for all connections.

## Encryption

```powershell
Set-SmbShare -Name Finance -EncryptData $true             # one share
Set-SmbServerConfiguration -EncryptData $true             # the whole server
```

Clients that only know version 2 can't connect then. An encrypted connection doesn't need signing as well.

## Version 1

```powershell
# Is it still there?
Get-WindowsFeature FS-SMB1                                  # server
Get-WindowsOptionalFeature -Online -FeatureName SMB1Protocol  # client

# Who still uses it? Record this for some weeks
Set-SmbServerConfiguration -AuditSmb1Access $true
Get-WinEvent -LogName Microsoft-Windows-SMBServer/Audit -MaxEvents 50 | Select-Object TimeCreated, Message

# Then remove it (needs a restart)
Uninstall-WindowsFeature FS-SMB1
```

If an old scanner or device needs version 1, don't bring it back on the file server. Let the device send by e-mail or SFTP, or replace it.

## Several network paths

With **multichannel**, SMB uses several network cards by itself. You don't have to set anything up.

```powershell
Get-SmbMultichannelConnection
Get-NetAdapterRss | Select-Object Name, Enabled
```

If the client uses a slow network too, allow only the right cards:

```powershell
New-SmbMultichannelConstraint -ServerName fs01 -InterfaceAlias "Storage1","Storage2"
```

## Sources

- [Microsoft: Control SMB signing](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-signing)
- [Microsoft: SMB security and encryption](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-security)
- [Microsoft: Detect and disable SMBv1](https://learn.microsoft.com/en-us/windows-server/storage/file-server/troubleshoot/detect-enable-and-disable-smbv1-v2-v3)

## See also

- [SMB Troubleshooting](../troubleshooting/index.md)
- [Shares](../shares/index.md)
