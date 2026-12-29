---
tags:
  - windows
  - troubleshooting
search:
  boost: 1.5
description: "Fix common Windows Server problems: slow servers, full drives, surprise restarts, services, updates, Remote Desktop, time, and lost domain trust."
---
# Windows Server — Common Issues

<div class="kb-summary">
Find the problem, check the cause, then make the smallest fix.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
a: "What changed?"
b: "Read the event logs"
q: "Is the cause clear?" {shape: diamond}
c: "Make one small fix"
d: "Collect data and escalate"
a -> b -> q
q -> c: "Yes"
q -> d: "No"
```

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** administrator on the server
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle brackets>` with your own value

## Start Here

1. Ask what changed: updates, new software, network or passwords.
2. Read the errors from around the time it started:

    ```powershell
    Get-WinEvent -FilterHashtable @{LogName='System','Application'; Level=1,2; StartTime=(Get-Date).AddHours(-4)} | Select-Object TimeCreated, ProviderName, Id, Message
    ```

3. Check if other servers have the same problem. If they do, look at what they share.

Don't restart first. A restart can remove the evidence.

## The Server Is Slow

Find out which part is busy. Compare the numbers with the [limits](../../operations/health-checks/index.md#performance-limits).

```powershell
Get-Counter -SampleInterval 5 -MaxSamples 6 -Counter '\Processor Information(_Total)\% Idle Time','\Memory\Available MBytes','\LogicalDisk(*)\Avg. Disk sec/Read','\LogicalDisk(*)\Avg. Disk sec/Write'
```

**Processor:** see who uses it now. Here, 100 means one whole processor:

```powershell
(Get-Counter '\Process(*)\% Processor Time' -SampleInterval 5).CounterSamples | Where-Object InstanceName -notin '_total','idle' | Sort-Object CookedValue -Descending | Select-Object -First 10 InstanceName, CookedValue
```

If it's `svchost`, `tasklist /svc` shows which services are inside. If it's `system`, suspect a driver.

**Memory:** see who uses the most:

```powershell
Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 10 Name, Id, @{n='MB';e={[math]::Round($_.WorkingSet64/1MB)}}
```

A process that grows for days and never gets smaller probably has a leak. Restart that service, and tell the vendor. SQL Server uses a lot of memory on purpose.

**Disk:** if it's slow but not busy, check the storage or the VM host too.

## A Drive Is Full

1. Find the biggest folders:

    ```powershell
    Get-ChildItem <drive>:\ -Directory -Force -ErrorAction SilentlyContinue | ForEach-Object {
        [pscustomobject]@{
            GB     = [math]::Round((Get-ChildItem $_.FullName -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum / 1GB, 1)
            Folder = $_.FullName
        }
    } | Sort-Object GB -Descending | Select-Object -First 10
    ```

2. Look at the usual causes:

    | Cause | What to do |
    |---|---|
    | Old application or IIS logs | Move or delete old ones, and set a limit |
    | Memory dumps, such as `C:\Windows\MEMORY.DMP` | Delete after support has what it needs |
    | Shadow copies | See them with `vssadmin list shadowstorage` |
    | Old Windows updates | Clean the component store, as below |
    | Normal growth | [Make the drive bigger](../../operations/procedures/index.md#grow-a-drive) |

3. Clean up old update files the supported way:

    ```cmd
    DISM /Online /Cleanup-Image /AnalyzeComponentStore
    DISM /Online /Cleanup-Image /StartComponentCleanup
    ```

Never delete files in `C:\Windows\WinSxS` or `C:\Windows\Installer` by hand. On a database server, never delete the database's log files.

## The Server Restarted by Itself

```powershell
Get-WinEvent -FilterHashtable @{LogName='System'; Id=41,1001,1074,6008} -MaxEvents 20 | Sort-Object TimeCreated | Format-List TimeCreated, ProviderName, Id, Message
```

| Event | Meaning |
|---|---|
| 1074 | A person or program asked for it. The message says who |
| 6008 | The last shutdown was unexpected |
| 41 (Kernel-Power) | Windows didn't shut down cleanly: a crash, a hang or a power loss |
| 1001 (bugcheck) | Windows crashed, and may have saved a memory dump |

- **With 1001:** keep the dump file, and note the code. Look for a new driver or update just before it
- **With 41 and no 1001:** check the power, the hardware log and the VM host

## A Service Won't Start

```powershell
Get-Service <name> | Select-Object Status, StartType, ServicesDependedOn
Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='Service Control Manager'; StartTime=(Get-Date).AddHours(-4)} | Select-Object TimeCreated, Id, Message
```

| Event | Usual cause |
|---|---|
| 7000 with "logon failure" | The service account's password changed, or it lost the right to log on as a service |
| 7000 or 7009 with a timeout | The service took too long. The server may be overloaded |
| 7001 | Another service that it needs didn't start. Fix that one first |
| 7031 or 7034 | It crashed. Look for event 1000 in the Application log |

## An Update Fails

1. Check the free space on `C:`, then restart and try once more.
2. Repair the Windows files, in this order:

    ```cmd
    DISM /Online /Cleanup-Image /RestoreHealth
    sfc /scannow
    ```

    Without internet access, copy the files from a healthy server of the same version. Add `/Source:\\<server>\c$\windows /LimitAccess` to the DISM command.

3. If it still fails, make Windows rebuild its download folder:

    ```cmd
    net stop wuauserv
    ren C:\Windows\SoftwareDistribution SoftwareDistribution.old
    net start wuauserv
    ```

4. Look for the error code in `C:\Windows\Logs\CBS\CBS.log`, and in [Microsoft's list](https://learn.microsoft.com/en-us/troubleshoot/windows-client/installing-updates-features-roles/common-windows-update-errors).

## Remote Desktop Doesn't Connect

1. From your computer, test the port:

    ```powershell
    Test-NetConnection <server> -Port 3389
    ```

2. If that fails, use the console or PowerShell remoting. Check the listener and the setting:

    ```powershell
    qwinsta
    (Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Terminal Server').fDenyTSConnections
    Get-NetFirewallRule -DisplayGroup "Remote Desktop" | Select-Object DisplayName, Enabled, Profile
    ```

    `rdp-tcp` should say `Listen`, and the setting should be `0`. If it goes back to `1`, a Group Policy sets it. Look in `gpresult /h C:\Temp\gp.html`.

3. If the port works but the login fails, check that the user is in **Remote Desktop Users** and that the account isn't locked.
4. If all sessions are used, `quser` shows them. End an old one with `logoff <id>`, after you ask its owner.

## The Time Is Wrong

Kerberos logins fail when the clock is more than five minutes off.

```cmd
w32tm /query /source
w32tm /query /status
```

On a domain member, go back to the domain's time:

```cmd
w32tm /config /syncfromflags:domhier /update
w32tm /resync /rediscover
```

On a virtual machine, check that the host isn't changing the clock too.

## The Server Lost Its Domain Trust

The error is "The trust relationship between this workstation and the primary domain failed". It often follows a restore from an old backup or snapshot.

Log in with a local administrator account:

```powershell
Test-ComputerSecureChannel
Test-ComputerSecureChannel -Repair -Credential (Get-Credential)
```

The second command fixes it without leaving the domain. This is for member servers, not domain controllers.

## Verify

1. Repeat what failed at the start.
2. Check that no new errors appear in the logs for a while.
3. Run the [health check](../../operations/health-checks/index.md).
4. Write down the cause and the fix.

## If You Need Help

Collect the logs first. See [Diagnostics](../diagnostics/index.md) and [Escalation](../escalation/index.md).

## See also

- [Windows Server — Known issues](../../operations/common-issues/index.md)
- [Windows Server — Health checks](../../operations/health-checks/index.md)
- [Unexpected restarts (microsoft.com)](https://learn.microsoft.com/en-us/troubleshoot/windows-server/performance/troubleshoot-unexpected-reboots-system-event-logs)
