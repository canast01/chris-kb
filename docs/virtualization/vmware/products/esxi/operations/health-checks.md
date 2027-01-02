---
tags:
  - esxi
  - operations
  - vmware
  - vsphere-8
description: "Check all ESXi hosts in a few minutes with PowerCLI, and look deeper on one host: hardware, paths, network, time and versions."
---
# ESXi — Health Checks

<div class="kb-summary">
Check all hosts in a few minutes, then look deeper where something is wrong.

*Applies to: ESX 9.x and ESXi 8.0 U3*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Every day:\nall hosts"
q: "All good?" {shape: diamond}
b: "Done"
c: "Look deeper\non that host"
a -> q
q -> b: "yes"
q -> c: "no"
```
## Before you begin

- **Access:** *Read-only* in vCenter is enough for the daily routine
- **Tool:** PowerCLI, connected with `Connect-VIServer <vcenter>`
- **It only reads.** Nothing here changes a host

## Run This Routine

```powershell
# 1. Connected? Which version? How full?
Get-VMHost | Sort-Object Name | Select-Object Name, ConnectionState, Version, Build,
  @{N='CPU%';E={[math]::Round(100*$_.CpuUsageMhz/$_.CpuTotalMhz)}},
  @{N='RAM%';E={[math]::Round(100*$_.MemoryUsageGB/$_.MemoryTotalGB)}}
# 2. Alarms on hosts
Get-VMHost | ForEach-Object { $h = $_; $h.ExtensionData.TriggeredAlarmState |
  ForEach-Object { '{0}: {1} {2}' -f $h.Name, (Get-View $_.Alarm).Info.Name, $_.OverallStatus } }
# 3. Datastores with less than 20 % free
Get-Datastore | Where-Object { $_.FreeSpaceGB / $_.CapacityGB -lt 0.2 } |
  Select-Object Name, FreeSpaceGB, CapacityGB
# 4. Is the time service running?
Get-VMHost | Get-VMHostService | Where-Object Key -eq 'ntpd' | Select-Object VMHost, Running, Policy
```

| Good | Otherwise |
|---|---|
| all hosts `Connected` | `Maintenance`: who did it, and until when? `NotResponding`: [look here](../troubleshooting/diagnostics.md#5-not-connected-to-vcenter) |
| no alarms | read the alarm. Don't just set it to green |
| the same version and build in a cluster | plan the update |
| room to lose one host | look at CPU and RAM **without** the largest host |
| more than 20 % free | delete old snapshots, or add space |

With **PTP** instead of NTP, step 4 shows `False`. Then that's right.

## Look Deeper on One Host

In the vSphere Client: host → **Monitor → Hardware Health**. Or with SSH:

```bash
esxcli hardware ipmi sdr list                           # sensors
esxcli storage core path list | grep -i "state: dead"   # no answer is good
esxcli network nic list                                 # link and speed
esxcli network nic stats get -n vmnic0                  # do errors grow?
grep -iE "APD|PDL" /var/log/vmkernel.log | tail -20
```

**No sensors?** Look in the management card of the server, such as iDRAC or iLO. It knows the hardware best.

## Every Month

- [ ] Cluster → **Updates**: does every host match the image?
- [ ] Are there [new security advisories](https://www.broadcom.com/support/vmware-security-advisories) for your version?
- [ ] Is SSH off on all hosts?
- [ ] Do certificates, licenses or passwords end soon?
- [ ] Is there a saved [configuration of each host](backup-restore.md)?

## Verify

- Every host was in the list. None was left out because it was not connected
- Everything that isn't good has a ticket and a name

## See also

- [ESXi — Diagnostics](../troubleshooting/diagnostics.md)
- [ESXi — Procedures](procedures.md)
- [ESXi — CLI Reference](cli-reference.md)
