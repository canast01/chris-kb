---
tags:
  - vmware
description: "HA admission control in plain words: how much space to keep free for a failed host, the three methods, and why a green cluster can still be too full."
---
# HA Admission Control

<div class="kb-summary">
Keep enough room free, so that all VMs can start again when a host fails.

*Applies to: vSphere 7, 8 and 9*
</div>

## What it does

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Someone starts a VM"
b: "Is there still room\nfor a failed host?"
y: "VM starts"
n: "vCenter says no"
a -> b
b -> y: "yes"
b -> n: "no"
```

It only stops **you** from filling the cluster. When a host fails, HA starts as many VMs as it can, also without this rule.

## The big trap

Admission control counts **reservations**, not real use. A VM without a reservation counts as **32 MHz and 0 MB**, plus a little memory for the VM itself.

So a cluster can be **green and still much too full**. The VMs start after a failure, but they are slow.

**What helps:**

1. Set **Performance degradation VMs tolerate** to a low value, for example 0% or 25%. The default is 100%, and that means *never warn*.
2. Watch the real use. With 4 equal hosts, keep it **under 75%**, so that 3 hosts can carry everything.

| Equal hosts | Room for one failed host | Use at most |
|---|---|---|
| 3 | 33% | 67% |
| 4 | 25% | 75% |
| 8 | 13% | 87% |

## Three methods

| Method | How | When |
|---|---|---|
| **Cluster resource percentage** | Keeps a part of CPU and memory free. vCenter calculates it from the number of hosts that may fail | **Normal choice** |
| Slot policy | Divides hosts into equal pieces, as big as the largest reservation | Only if all VMs are similar. One big reservation spoils it |
| Dedicated failover hosts | Hosts stay empty and wait | If a rule demands it |

## Look

vSphere Client: cluster > **Configure > vSphere Availability > Edit > Admission Control**.

```powershell
Get-Cluster | Select-Object Name, HAEnabled, HAAdmissionControlEnabled, HAFailoverLevel

# real use of each cluster in percent
Get-Cluster | ForEach-Object {
  $h = $_ | Get-VMHost | Where-Object ConnectionState -eq 'Connected'
  [pscustomobject]@{
    Cluster = $_.Name; Hosts = $h.Count
    CpuPct = [math]::Round(100*($h|Measure-Object CpuUsageMhz -Sum).Sum/($h|Measure-Object CpuTotalMhz -Sum).Sum)
    MemPct = [math]::Round(100*($h|Measure-Object MemoryUsageGB -Sum).Sum/($h|Measure-Object MemoryTotalGB -Sum).Sum)
  }
}

# VMs with reservations: these take the space
Get-VM | Get-VMResourceConfiguration |
  Where-Object { $_.CpuReservationMhz -gt 0 -or $_.MemReservationGB -gt 0 } |
  Select-Object VM, CpuReservationMhz, MemReservationGB
```

## A VM doesn't start: "Insufficient resources"

1. Is a host missing, or in maintenance mode? Bring it back.
2. Look for a VM with a very large reservation.
3. Then add a host, or move VMs away.

**Don't switch admission control off to get the VM started.** If you must, write down who switches it on again, and when.

More steps: [HA admission control breach](../scenarios/ha-admission-control-breach.md).

Sources: [admission control](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/vsphere-ha-admission-control.html), [percentage](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/vsphere-ha-admission-control/cluster-resources-percentage-admission-control.html), [slots](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/vsphere-ha-admission-control/slot-policy-admission-control.html)

## See also

- [How HA works inside](../../internals/ha-deep-dive/index.md)
- [Host isolation](../host-isolation-response/index.md)
