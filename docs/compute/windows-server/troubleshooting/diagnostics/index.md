---
tags:
  - troubleshooting
  - windows
search:
  boost: 1.5
description: "Collect Windows Server evidence: event logs, performance counters, network traces and central event forwarding."
---
# Windows Server — Diagnostics

<div class="kb-summary">
How to collect event logs, performance data and network traces from a Windows server, without losing evidence.

*Applies to: Windows Server 2019 / 2022 / 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "What do you\nneed to know?" {shape: diamond}
a: "Event logs"
b: "Performance\ncounters"
c: "Network trace"
q -> a: "an error,\na crash"
q -> b: "it's slow"
q -> c: "it can't\nconnect"
```

## Before you begin

- **Access:** local administrator on the server. Open PowerShell **as administrator**.
- **Copy the logs before you restart or change anything.** Full logs overwrite their oldest events.
- **Sensitive data:** logs and traces can hold user names, addresses and data. Store and send them safely.
- Create the folder first: `New-Item -ItemType Directory C:\Logs -Force`

## Read the event logs

```powershell
# Critical (1) and error (2) events from the last 24 hours
Get-WinEvent -FilterHashtable @{ LogName='System','Application'; Level=1,2; StartTime=(Get-Date).AddDays(-1) } |
    Select-Object TimeCreated, LogName, ProviderName, Id, Message -First 50 | Format-List

# One event ID
Get-WinEvent -FilterHashtable @{ LogName='System'; Id=41,6008 } -MaxEvents 10
```

Events **41** and **6008** mean Windows didn't shut down cleanly. They don't say why.

## Save the event logs

```powershell
$d = Get-Date -Format 'yyyyMMdd-HHmm'
'System', 'Application', 'Security' | ForEach-Object {
    wevtutil epl $_ "C:\Logs\$env:COMPUTERNAME-$_-$d.evtx"
}
Get-ChildItem C:\Logs\*.evtx
```

Use `.evtx` files for support, because they keep every detail. For a spreadsheet:

```powershell
Get-WinEvent -FilterHashtable @{ LogName='System'; Level=2; StartTime=(Get-Date).AddDays(-7) } |
    Select-Object TimeCreated, Id, ProviderName, Message |
    Export-Csv C:\Logs\SystemErrors.csv -NoTypeInformation
```

## Check log size

```powershell
Get-WinEvent -ListLog System, Application, Security |
    Select-Object LogName, LogMode, RecordCount,
        @{N='SizeMB'; E={[math]::Round($_.FileSize/1MB,1)}},
        @{N='MaxMB'; E={[math]::Round($_.MaximumSizeInBytes/1MB,1)}}

# Example: let the Security log grow to 1 GB
wevtutil sl Security /ms:1073741824
```

- If Group Policy sets the size, change it there.
- **Don't clear a log to fix a problem.** It destroys evidence, and clearing the Security log is itself recorded as event 1102.

## Performance

### A quick look

```powershell
# CPU, five samples
Get-Counter '\Processor(_Total)\% Processor Time' -SampleInterval 2 -MaxSamples 5

# Free memory
$os = Get-CimInstance Win32_OperatingSystem
'{0:N1} GB free of {1:N1} GB' -f ($os.FreePhysicalMemory/1MB), ($os.TotalVisibleMemorySize/1MB)

# Most memory
Get-Process | Sort-Object WorkingSet64 -Descending |
    Select-Object -First 10 Name, Id, @{N='MemMB'; E={[math]::Round($_.WorkingSet64/1MB)}}

# Most CPU time since each process started, in SECONDS, not percent
Get-Process | Sort-Object CPU -Descending | Select-Object -First 10 Name, Id, CPU
```

A process that has run for months can be first in the last list and still be idle now.

### Microsoft's limits

| Counter | Healthy | Warning | Critical |
|---|---|---|---|
| `LogicalDisk\Avg. Disk sec/Read` and `sec/Write` | Under 15 ms | Over 25 ms | Over 50 ms |
| `Memory\Available MBytes` | Over 10%, or at least 4 GB | Under 10% | Under 1%, or under 500 MB |
| `Memory\% Committed Bytes In Use` | 0–50% | 60–80% | 80–100% |

- The disk counters show **seconds**, so 0.025 is 25 ms.
- Short spikes are normal. Look into disk delays that last a minute or more.
- Compare with the same server on a normal day. That tells you more than any fixed limit.

### Record for hours

```powershell
$c = '\Processor(_Total)\% Processor Time', '\Memory\Available MBytes',
     '\LogicalDisk(*)\Avg. Disk sec/Read', '\LogicalDisk(*)\Avg. Disk sec/Write',
     '\Network Interface(*)\Bytes Total/sec', '\Process(*)\% Processor Time'
logman create counter PerfBaseline -c $c -si 00:00:15 -f bincirc -max 500 -o C:\PerfLogs\baseline
logman start PerfBaseline
```

It keeps the newest 500 MB. **It doesn't start again after a restart.** Stop it when you have caught the problem, then open the file in Performance Monitor:

```powershell
logman stop PerfBaseline
```

## Network trace

Start the trace, **repeat the problem**, then stop it:

```powershell
netsh trace start capture=yes tracefile=C:\Logs\nettrace.etl maxsize=512 filemode=circular
# repeat the problem now
netsh trace stop
```

Wait until the stop command finishes, because it writes the file then. A trace can contain passwords and data that weren't encrypted.

## Send events to one server

Windows Event Forwarding (WEF) collects events from many servers.

1. On the collector, run `wecutil qc`.
2. In Event Viewer on the collector, create a subscription under **Subscriptions**.
3. For subscriptions that the servers start themselves, set this Group Policy: **Computer Configuration > Administrative Templates > Windows Components > Event Forwarding > Configure target Subscription Manager**.
4. WinRM must run on the servers. For the **Security** log, add **Network Service** to the **Event Log Readers** group on each server.
5. Check it on the collector:

    ```powershell
    wecutil es
    wecutil gr "<subscription name>"
    ```

It works when each server shows as active and new events arrive in **Forwarded Events**. For ports, see
[event forwarding](../../architecture/ports.md#event-forwarding).

## Sysmon, if you use it

```powershell
# 1 = a process started, 3 = a network connection
Get-WinEvent -FilterHashtable @{ LogName='Microsoft-Windows-Sysmon/Operational'; Id=1,3 } -MaxEvents 20 |
    Format-List TimeCreated, Id, Message
```

Event 3 is **off by default** in Sysmon. You turn it on in its configuration.

## For a support case

```powershell
msinfo32 /report "C:\Logs\msinfo32-$env:COMPUTERNAME.txt"
```

Send this file, the saved `.evtx` files, the exact error, and **the time of the problem with its time zone**. `msinfo32` can take some minutes.

## Verify

The evidence is ready when each file opens on **another** computer and covers the time of the problem.

Nothing here was run on a real server.

Sources: [performance problems and limits](https://learn.microsoft.com/en-us/troubleshoot/windows-server/performance/troubleshoot-performance-problems-in-windows),
[wevtutil](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil),
[logman](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/logman-create-counter),
[netsh trace](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/netsh-trace),
[wecutil](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wecutil),
[event forwarding](https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/use-windows-event-forwarding-to-assist-in-intrusion-detection),
[Get-Process](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/get-process),
[Sysmon](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon)

---

## See also

- [Windows Server — Common Issues](../common-issues/index.md)
- [Windows Server — Escalation](../escalation/index.md)
- [Windows Server — Health Checks](../../operations/health-checks/index.md)
