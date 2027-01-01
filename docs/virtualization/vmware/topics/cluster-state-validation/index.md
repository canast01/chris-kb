---
tags:
  - vmware
description: "One read-only PowerCLI script and a few vSAN commands to compare a vSphere cluster before and after a change."
---
# Cluster State Validation

<div class="kb-summary">
The same quick checks before and after each change.

*Applies to: vSphere and vSAN 7, 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Check the cluster"
q: "All healthy?"
n: "Repair first"
c: "Make the change"
b: "Same checks again,\ncompare"
a -> q
q -> n: "no"
n -> a
q -> c: "yes"
c -> b
```

## Check a cluster

This only reads. It saves the result, so that you can compare it later.

```powershell
$name = '<cluster>'
$c = Get-Cluster $name
$h = Get-VMHost -Location $c
$on = $h | Where-Object ConnectionState -eq 'Connected'

[pscustomobject]@{
  Time          = Get-Date
  HA            = $c.HAEnabled
  AdmissionCtrl = $c.HAAdmissionControlEnabled
  DRS           = "$($c.DrsEnabled) $($c.DrsAutomationLevel)"
  Hosts         = $h.Count
  Connected     = $on.Count
  VMsOn         = @(Get-VM -Location $c | Where-Object PowerState -eq 'PoweredOn').Count
  CpuPct        = [math]::Round(100*($on|Measure-Object CpuUsageMhz -Sum).Sum/($on|Measure-Object CpuTotalMhz -Sum).Sum)
  MemPct        = [math]::Round(100*($on|Measure-Object MemoryUsageGB -Sum).Sum/($on|Measure-Object MemoryTotalGB -Sum).Sum)
  Builds        = ($h.Build | Sort-Object -Unique) -join ', '
} | Tee-Object -Variable r | Format-List
$r | Export-Csv ".\$name-state.csv" -Append -NoTypeInformation

# open alarms
$c.ExtensionData.TriggeredAlarmState | ForEach-Object {
  [pscustomobject]@{ Object = (Get-View $_.Entity -Property Name).Name
    Alarm = (Get-View $_.Alarm).Info.Name; Status = $_.OverallStatus; Since = $_.Time }
}
```

**With vSAN**, on one host:

```bash
esxcli vsan cluster get                         # member count is right?
esxcli vsan health cluster list                 # all green?
esxcli vsan debug object health summary get     # only "healthy" has objects
esxcli vsan debug resync summary get            # nothing left to copy
```

## Good result

| Check | Good |
|---|---|
| Hosts and connected hosts | The same number |
| HA, admission control | On |
| DRS | On, fully automated |
| Builds | **One** build. More only during an upgrade |
| VMs switched on | The same before and after |
| CPU and memory | Room for one host less: with 4 equal hosts below 75% |
| Alarms | None that nobody can explain |
| vSAN | Healthy, no copying |

**Not good? Repair it first**, and only then start the change. Otherwise you won't know afterwards what caused a problem.

## See also

- [Time and DNS](../time-dns-validation/index.md)
- [HA admission control](../ha-admission-control/index.md)
