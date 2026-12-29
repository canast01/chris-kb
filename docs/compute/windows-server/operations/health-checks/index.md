---
tags:
  - windows
  - operations
description: "A Windows Server health check: restarts, disks, memory, processor, services, event logs, time, updates and backups, with the limits Microsoft uses."
---
# Windows Server — Health Checks

<div class="kb-summary">
A short check of one server, what good looks like, and where to go if a check fails.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
a: "Run the routine"
q: "Anything outside the limits?" {shape: diamond}
b: "Note it and finish"
c: "Compare with a normal day"
d: "Open Common issues"
a -> q
q -> b: "No"
q -> c: "Yes"
c -> d: "Still wrong"
```

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.


## Before you begin

- **Access:** administrator on the server. Everything here only reads
- **Know what's normal:** save the results from a good day. A busy server can look "bad" and be fine

## Run This Routine

```powershell
# 1. Version and last restart
Get-ComputerInfo -Property WindowsProductName, OsBuildNumber, OsLastBootUpTime

# 2. Free space
Get-Volume | Where-Object DriveLetter | Select-Object DriveLetter, HealthStatus, @{n='FreeGB';e={[math]::Round($_.SizeRemaining/1GB,1)}}, @{n='FreePct';e={if($_.Size){[math]::Round(100*$_.SizeRemaining/$_.Size)}}}

# 3. Processor, memory and disk speed, for one minute
Get-Counter -SampleInterval 5 -MaxSamples 12 -Counter '\Processor Information(_Total)\% Idle Time','\Memory\Available MBytes','\Memory\% Committed Bytes In Use','\LogicalDisk(*)\Avg. Disk sec/Read','\LogicalDisk(*)\Avg. Disk sec/Write'

# 4. Automatic services that aren't running
Get-CimInstance Win32_Service -Filter "StartMode='Auto' AND State<>'Running'" | Select-Object Name, State, ExitCode

# 5. Errors since yesterday, grouped
Get-WinEvent -FilterHashtable @{LogName='System','Application'; Level=1,2; StartTime=(Get-Date).AddDays(-1)} -ErrorAction SilentlyContinue | Group-Object ProviderName, Id | Sort-Object Count -Descending | Select-Object Count, Name

# 6. Time
w32tm /query /status

# 7. Newest updates
Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 5

# 8. Antivirus, if you use Microsoft Defender
Get-MpComputerStatus | Select-Object RealTimeProtectionEnabled, AntivirusSignatureLastUpdated
```

On a server in another language, the counter names are translated, so step 3 needs the local names.

## What Good Looks Like

| Check | Good | Look closer |
|---|---|---|
| Last restart | Matches your last change | You can't explain it |
| Free space | Enough for the growth you expect | Falling fast, or close to your alert limit |
| Services | Only ones you know about are stopped | A service your application needs |
| Errors | The same few as on a good day | New ones, or many of one kind |
| Time | A source you chose, and a recent sync | `Local CMOS Clock` or `Free-running System Clock` |
| Updates | This month's update is there | Older than your patch schedule allows |
| Backup | [Finished with result 0](../backup-restore/index.md#check-the-last-backup) | Any other result |

## Performance Limits

These are the limits in Microsoft's own troubleshooting guide. Short peaks are fine. Look into it if it lasts more than a minute.

| Counter | Healthy | Warning | Critical |
|---|---|---|---|
| Processor `% Idle Time` | Over 20% | Under 20% | Under 10% |
| `Available MBytes` | Over 10% of memory, or 4 GB | Under 10% | Under 1%, or 500 MB |
| `% Committed Bytes In Use` | Under 50% | 60 to 80% | Over 80% |
| `Avg. Disk sec/Read` and `Write` | Under 0.015 (15 ms) | Over 0.025 | Over 0.050 |

Microsoft gives no single limit for free disk space. Choose one that leaves you time to react.

## Save a Longer Recording

For a problem that comes and goes, record the counters. This command uses at most 500 MB:

```cmd
logman create counter ServerCheck -o "C:\PerfLogs\ServerCheck.blg" -f bincirc -max 500 -si 00:00:15 -c "\Processor Information(*)\*" "\Memory\*" "\LogicalDisk(*)\*" "\Process(*)\*" "\Network Interface(*)\*"
logman start ServerCheck
```

After the problem has happened again, stop it and open the file in Performance Monitor:

```cmd
logman stop ServerCheck
```

## If a Check Fails

| Problem | Go to |
|---|---|
| Processor, memory or disk | [The server is slow](../../troubleshooting/common-issues/index.md#the-server-is-slow) |
| Free space | [A drive is full](../../troubleshooting/common-issues/index.md#a-drive-is-full) |
| A restart nobody planned | [The server restarted by itself](../../troubleshooting/common-issues/index.md#the-server-restarted-by-itself) |
| A service | [A service won't start](../../troubleshooting/common-issues/index.md#a-service-wont-start) |
| Time | [The time is wrong](../../troubleshooting/common-issues/index.md#the-time-is-wrong) |

## See also

- [Windows Server — Scripts](../scripts/index.md)
- [Windows Server — Procedures](../procedures/index.md)
- [Performance troubleshooting guide (microsoft.com)](https://learn.microsoft.com/en-us/troubleshoot/windows-server/performance/troubleshoot-performance-problems-in-windows)
