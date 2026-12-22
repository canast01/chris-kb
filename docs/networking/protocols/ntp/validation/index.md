---
tags:
  - networking
description: "Check NTP after a change or before a go-live: limits, commands for one system and for many, monitoring, and what to do when it fails."
---
# NTP Validation

<div class="kb-summary">
Check three things: a selected source, a small offset, and more than one source that answers. Then do the same for all systems at once, because one wrong clock is enough for trouble.

*Applies to: Linux with chrony · Windows Server · VMware ESXi*
</div>

```d2
direction: right

a: "Source\nselected?"
b: "Offset\nsmall?"
c: "Three sources\nanswer?"
d: "Still right after\na restart?"
e: "In monitoring"

a -> b -> c -> d -> e
```

## Limits

| What | Good | Look at it | Act now |
|---|---|---|---|
| Offset | Under 0.1 s | 0.1 to 1 s | Over 1 s |
| Sources that answer | 3 or more | 2 | 0 or 1 |
| Kerberos | – | Over 1 minute | 5 minutes: sign-ins fail |

These are practical values for normal servers. Clusters, databases and trading systems can need much smaller ones, so look in their documentation.

## One system

```bash
# Linux
systemctl is-active chronyd              # Ubuntu: chrony
chronyc tracking | grep -E 'Reference|System time|Leap'
chronyc sources
```

```powershell
# Windows
w32tm /query /source
w32tm /stripchart /computer:dc01.corp.example.com /samples:3 /dataonly
```

After a new setup, wait some minutes. Restart the system once and check again, because a service that isn't enabled only shows then.

In a script, this waits until the clock is right (at most 10 tries, offset under 0.1 seconds):

```bash
chronyc waitsync 10 0.1
```

## Many systems

```bash
# Ansible: the shell module is needed for the pipe
ansible all -m shell -a "chronyc -n tracking | grep -E 'System time|Leap'"
```

```powershell
# All domain controllers
w32tm /monitor

# Windows servers
$servers = Get-ADComputer -Filter "OperatingSystem -like '*Server*'" | Select-Object -ExpandProperty DNSHostName
Invoke-Command -ComputerName $servers -ScriptBlock { w32tm /query /source } |
  Sort-Object PSComputerName | Format-Table PSComputerName, @{n='Source';e={$_}}
```

## Monitoring

Let your monitoring measure the offset against **your own** time servers, and set alarms at 0.1 and 1 second. Also set one for "not synchronized for an hour", because the offset grows slowly after the synchronization stops.

## If it fails

| Problem | First step |
|---|---|
| No source answers | [Firewall](../firewalls/index.md#test) |
| Sources answer, but none is selected | `chronyc selectdata` |
| Windows shows "Local CMOS Clock" | [Set it again](../sources/index.md#windows-domain) |
| The offset comes back again and again | [Second program or VM](../drift/index.md#virtual-machines) |
| Clock is right, but Kerberos still fails | Get a new ticket: `kinit`, or `klist purge` on Windows. Check the clock of the **other** side too |

## Sources

- [chronyc(1): waitsync, tracking](https://chrony-project.org/doc/latest/chronyc.html)
- [Microsoft: Windows Time service tools](https://learn.microsoft.com/en-us/windows-server/networking/windows-time-service/windows-time-service-tools-and-settings)

## See also

- [Sync state](../sync-state/index.md)
- [Drift](../drift/index.md)
