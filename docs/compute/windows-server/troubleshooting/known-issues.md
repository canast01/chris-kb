---
tags:
  - troubleshooting
  - windows-server
  - known-issues
description: "Catalog of known Windows Server bugs, error codes, and workarounds covering WinRM, RDP, patching, and storage."
---
# Windows Server — Known Issues and Error Codes

<div class="kb-summary">
Catalog of known Windows Server bugs, error codes, and workarounds covering WinRM, RDP, patching, and storage.

*Applies to: Windows Server 2019 / 2022*
</div>
![Windows Server — Known Issues and Error Codes](../../../assets/compute-windows-server-troubleshooting-known-issues.svg)





```d2
direction: down

symptom: Identify Symptom {shape: diamond}
remote_management: "Remote Management" {shape: rectangle}
patching: "Patching" {shape: rectangle}
storage: "Storage" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> remote_management: investigate
symptom -> patching: investigate
symptom -> storage: investigate
remote_management -> resolution
patching -> resolution
storage -> resolution
```

## Before you begin

- Windows Event Viewer (System, Application, Security logs) is the primary diagnostic source.
- `Get-WinEvent -FilterHashtable @{LogName='System'; Level=1,2} -MaxEvents 50` for recent errors.
- For remote management issues, always check WinRM and firewall first.

## Remote Management

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| `WinRM cannot complete the operation` | Windows Server 2019/2022 | WinRM service stopped or TCP 5985/5986 blocked | Enable WinRM: `winrm quickconfig`; verify TCP 5985 from management host | N/A |
| RDP `The connection was denied` | All | Remote Desktop not enabled or Windows Firewall blocking 3389 | Enable RDP via `sysdm.cpl → Remote`; allow TCP 3389 in Windows Firewall | N/A |
| `CredSSP encryption oracle remediation` RDP error | Windows 2019 | CredSSP protocol version mismatch between client and server (post-May 2018 patch) | Apply CredSSP patch to both client and server; or set `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\CredSSP\Parameters\AllowEncryptionOracle = 2` only as a short-term last resort: it leaves connections open to attack. Set it back as soon as both sides are patched | Fully patched systems |

## Patching

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| Windows Update stuck at 0% | All | BITS or wuauserv service in bad state | Restart update services: `net stop wuauserv; net stop bits; net start wuauserv; net start bits` | N/A |
| `0x800705B4` Windows Update error | All | Windows Update service timeout | Run: `sfc /scannow`; if fails: `DISM /Online /Cleanup-Image /RestoreHealth` | N/A |
| WSUS client not scanning | All | WSUS GPO pointing to wrong WSUS server or WSUS certificate error | Check GPO: `gpresult /H report.html`; verify WSUS URL and cert | N/A |

## Storage

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| Disk `Online (Errors)` in Disk Management | All | File system errors on volume | Check the disk hardware and make sure there is a good backup. Start with a read-only `chkdsk <drive>:`; plan downtime before running `chkdsk <drive>: /f` | N/A |
| Storage Spaces `Degraded` after disk replacement | Windows Server 2019/2022 | New disk not added to Storage Pool automatically | Add disk to pool: `Add-PhysicalDisk -StoragePoolFriendlyName <pool> -PhysicalDisks <disk>` | N/A |

## See also

- [Windows Server — Common Issues](../common-issues/)
- [Active Directory — Known Issues](../../active-directory/troubleshooting/known-issues/)
- [SQL Server — Known Issues](../../sql-server/troubleshooting/known-issues/)
