---
title: SMB
tags:
  - networking
description: "SMB explained: Windows file shares, versions, signing and encryption, share and NTFS rights, and the first commands for Windows and Linux."
---

# SMB

<div class="kb-summary">
SMB is the protocol for Windows file shares. It needs only TCP port 445. Turn version 1 off everywhere, and require signing.

*Applies to: Windows Server 2019 to 2025 · Windows 10 and 11 · Linux with Samba or cifs-utils*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="shares/"><strong>Shares</strong><span>Create, hide, encrypt, and use DFS paths.</span></a>
<a class="kb-card" href="permissions/"><strong>Share permissions</strong><span>The first of two checks.</span></a>
<a class="kb-card" href="ntfs/"><strong>NTFS permissions</strong><span>The second check, inheritance and icacls.</span></a>
<a class="kb-card" href="sessions/"><strong>Sessions</strong><span>Who is connected, open files, signing.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>No access, wrong password, slow copies.</span></a>
</div>

## In one picture

```d2
shape: sequence_diagram

c: "Client"
s: "File server (TCP 445)"
d: "Domain controller"

c -> s: "Which versions can you do?"
s -> c: "3.1.1, signing required"
c -> d: "Ticket for this server, please"
d -> c: "Kerberos ticket"
c -> s: "Sign in with the ticket"
c -> s: "Open the share"
s -> c: "Share rights, then NTFS rights"
```


## Versions

| Version | Since | Judgement |
|---|---|---|
| 1.0 | Before Vista | **Turn it off.** Unsafe, and used by ransomware |
| 2.0.2, 2.1 | Vista, Windows 7 | Works, but without encryption |
| 3.0, 3.0.2 | Windows 8, Server 2012 | Encryption, several network paths at once |
| 3.1.1 | Windows 10, Server 2016 | Use this one. Protected against downgrades |

Client and server agree on the newest version that both know.

## What changed in Windows Server 2025 and Windows 11 24H2

- Windows 11 24H2 (Pro, Enterprise, Education) requires signing in both directions. Windows Server 2025 requires it for **outgoing** connections.
- So old storage devices without signing, and shares without a password (guest), can't be reached any more. Turn on signing on that device instead of turning it off on Windows.

## Ports

| Port | For |
|---|---|
| TCP 445 | All SMB traffic today |
| UDP 443 | SMB over QUIC, if you've set it up |
| TCP 139, UDP 137 and 138 | Only for very old systems. Keep them closed |

!!! danger "Never open port 445 to the internet"
    Use a VPN or SMB over QUIC. An open 445 is attacked within minutes.

## First commands

```powershell
# Client
Test-NetConnection fs01.corp.example.com -Port 445
Get-SmbConnection | Select-Object ServerName, ShareName, UserName, Dialect, Signed, Encrypted

# Server
Get-SmbShare
Get-SmbSession
```

```bash
# Linux
smbclient -L //fs01.corp.example.com -U jsmith
sudo mount -t cifs //fs01.corp.example.com/projects /mnt/projects -o credentials=/root/.smb-projects,uid=1001,gid=1001
```

The credentials file has the lines `username=`, `password=` and `domain=`, and only root may read it (`chmod 600`). Don't put a password in the command or in `/etc/fstab`.

## Sources

- [Microsoft: SMB features](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-feature-descriptions)
- [Microsoft: SMB security hardening](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-security-hardening)
- [Microsoft: Control SMB signing](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-signing)
