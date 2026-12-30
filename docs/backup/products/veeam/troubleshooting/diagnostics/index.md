---
tags:
  - veeam
  - troubleshooting
description: "Find the cause of a Veeam problem: job statistics, log locations on Windows and Linux, port tests, CBT, file check and the log export for support."
---
# Veeam — Diagnostics

<div class="kb-summary">
Where to look, in which order, and how to collect logs.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "1. Job\nstatistics"
b: "2. Task\nlog"
c: "3. Name\nand port"
d: "4. The\nmachine"
e: "5. Export\nlogs"
a -> b
b -> c
c -> d
d -> e
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Backup Viewer to look, administrator of the servers for the logs
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

## 1. What Happened?

**Home > Last 24 Hours**, or **History** for older runs. Double-click the run, and choose the machine. Write down:

- The exact text of the **first** error, and its time
- The proxy, and the mode in brackets: `[san]`, `[hotadd]`, `[nfs]` or `[nbd]`
- The bottleneck

Compare with the last good run.

## 2. Where the Logs Are

| Server | Folder |
|---|---|
| Windows backup server, proxy, repository | `%ProgramData%\Veeam\Backup` |
| Appliance, installed new with 13.1 or later | `/var/lib/veeam/VeeamBackupLogFolder` |
| Appliance, upgraded from 13.0 | `/var/log/VeeamBackup` |
| Linux proxy or repository | `/var/log/VeeamBackup` |
| Installation and upgrade on Windows | `%ProgramData%\Veeam\Setup\Temp` |
| Console | `%UserProfile%\AppData\Local\Veeam\Backup` on your computer |
| PowerShell | `%UserProfile%\AppData\Local\Veeam\Backup\VeeamPowerShell.log` |

Source: [Logging](https://helpcenter.veeam.com/docs/vbr/userguide/logging.html).

Each job has its own folder. Useful files in it:

| File | Content |
|---|---|
| `Job.<job>.Backup.log` | The whole job |
| `Task.<vm>.<id>.log` | One machine |
| `Agent.<job>.Source.<vm>.log` | Reading. **On the proxy** |
| `Agent.<job>.Target.<vm>.log` | Writing. On the repository |

```powershell
# Windows: the newest errors of one job
Get-ChildItem "$env:ProgramData\Veeam\Backup\<job>\*.log" |
    Select-String -Pattern 'Error', 'Failed' | Select-Object -Last 30
```

```bash
# Linux
sudo grep -rihE 'error|failed' /var/log/VeeamBackup/<job>/ | tail -30
```

**Read upwards from the error.** The cause is often some lines before it.

## 3. Name and Port

Test **from the server that has the problem**, not from your own computer.

```powershell
Resolve-DnsName <server>
Test-NetConnection <server> -Port 6162
```

```bash
getent hosts <server>
nc -zv <server> 6162
```

| From | To | Port |
|---|---|---|
| Proxy | vCenter | 443 |
| Proxy | ESXi host | 902 |
| Proxy | Repository | 6162 |
| Backup server | Windows server | 6160, 6162 |
| Console | Backup server | 443 |

All of them: [Ports](../../architecture/ports.md).

## 4. The Machine

- **vSphere:** old snapshots, **Consolidation needed**, free space on the datastore, recent tasks
- **Windows:** `vssadmin list writers`, free space on all disks, event log at the time of the error
- **Linux:** free space, and is the password or key still right?

## 5. Is a Backup File Damaged?

- **Best:** run a SureBackup job with **Perform backup integrity check**
- Or use the [validator](../../operations/cli-reference/index.md#check-backup-files) on a Windows backup server
- Version 13.2: [`veeam_check.py`](../../operations/scripts/index.md#veeam_checkpy) shows restore points that Veeam itself marked as corrupted

If one is damaged: start an **Active Full** now. Then check the storage. Keep the damaged files until support has seen them.

## 6. Collect Logs

1. Main menu > **Help** > **Support Information**
2. Choose **Export logs for this job**. For restores and other problems, choose the servers
3. Choose the last days: **one day more** than the age of the problem
4. Choose a folder. The result is a `.zip` file

Do this **soon**. Veeam deletes old logs by itself.

!!! warning "Logs show your network"
    They hold names of servers, accounts and paths. Send them only through the support portal, never by open mail.

Source: [KB1832](https://www.veeam.com/kb1832).

## See also

- [Common Issues](../common-issues/index.md)
- [Escalation](../escalation/index.md)
