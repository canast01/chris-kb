---
tags:
  - scenarios
  - vmware
description: "Find out if a cluster has enough CPU, memory and storage, when it runs out, and what to do before that."
---
# Capacity Planning

<div class="kb-summary">
Check that the cluster still works with one host missing. Then find out when it fills up, and order hardware early enough.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Measure CPU, memory\nand storage"
b: "Does it all fit with\none host missing?" {shape: diamond}
c: "Act now"
d: "When does it\nrun out?"
e: "Is that later than\nyour order time?" {shape: diamond}
f: "Clean up and\nresize VMs"
g: "Enough now?" {shape: diamond}
h: "Order hosts or disks"
i: "Check again\nnext month"

a -> b
b -> c: no
c -> f
b -> d: yes
d -> e
e -> i: yes
e -> f: no
f -> g
g -> i: yes
g -> h: no
```

## Step 1: Measure

```powershell
# One line for each cluster. "NoLargest" = without the biggest host
Get-Cluster | ForEach-Object {
  $h = $_ | Get-VMHost | Where-Object ConnectionState -eq 'Connected'
  if ($h) {
    $mem  = ($h | Measure-Object MemoryTotalGB -Sum).Sum
    $used = ($h | Measure-Object MemoryUsageGB -Sum).Sum
    $big  = ($h | Measure-Object MemoryTotalGB -Maximum).Maximum
    $cpu  = ($h | Measure-Object CpuTotalMhz -Sum).Sum
    $cu   = ($h | Measure-Object CpuUsageMhz -Sum).Sum
    $cb   = ($h | Measure-Object CpuTotalMhz -Maximum).Maximum
    [pscustomobject]@{
      Cluster         = $_.Name
      Hosts           = @($h).Count
      MemPct          = [math]::Round(100 * $used / $mem)
      MemPctNoLargest = if ($mem -gt $big) { [math]::Round(100 * $used / ($mem - $big)) } else { 'n/a' }
      CpuPct          = [math]::Round(100 * $cu / $cpu)
      CpuPctNoLargest = if ($cpu -gt $cb) { [math]::Round(100 * $cu / ($cpu - $cb)) } else { 'n/a' }
    }
  }
} | Format-Table -AutoSize
```

This shows **one moment**. Run it at the busiest time, or use the history in Aria Operations.

## Step 2: Check with one host missing

**Above 100% without the largest host means that the VMs won't all fit after a failure.** Leave room below 100% too, because load isn't constant.

An example with 4 hosts of 512 GB, and 1,400 GB in use:

| | Calculation | Result |
|---|---|---|
| Today | 1,400 of 2,048 GB | 68%. Looks fine |
| One host missing | 1,400 of 1,536 GB | **91%. Very tight** |

!!! warning "HA admission control doesn't answer this question"
    It counts what the VMs have **reserved**, not what they use. A VM without a reservation counts as **0 MB of memory** and 32 MHz of CPU ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)). So HA can say that everything is fine, while the VMs would be very slow after a failure.

## Step 3: Check the storage

Look at **Monitor → vSAN → Capacity**, or at the free space of each datastore.

- **Look at the real space.** With RAID-1, 100 GB of data uses 200 GB
- vSAN needs free space for repairs and for changes. The capacity page marks two limits: the **operations threshold** and the **host rebuild threshold** ([vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf))
- Past the host rebuild threshold, vSAN may not be able to repair everything after a host fails ([vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf))
- **Thin disks can grow.** Compare the space that you promised with the space that you have

An older version of this page gave 80% as the point where writes stop. That was wrong. For what happens at each level, see [vSAN capacity alarm](vsan-capacity-alarm.md).

## Step 4: Find out when it runs out

**With Aria Operations,** open the cluster, then the **Capacity** tab. It shows:

| Value | Meaning |
|---|---|
| **Time Remaining** | Days until the expected use passes the usable capacity |
| **Capacity Remaining** | What is left now, after room for HA |

It learns from the past, so **it doesn't know about new projects**. Add them with **Capacity → What-If Analysis** ([Aria Operations 8.18 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). "Optimized" doesn't mean "enough": a cluster can be well balanced and almost full ([Aria Operations 8.18 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)).

**Without it,** write down the use every month:

> Months left = (safe limit − use today) ÷ growth each month

For example: (85% − 70%) ÷ 3% = **5 months**.

**Compare that with how long an order takes**, from approval to a working host. If the order takes 4 months, you have 1 month to decide.

## Step 5: Clean up first

In Aria Operations, **Capacity → Reclaim** lists powered-off VMs, idle VMs, snapshots and orphaned disks.

!!! danger "Don't delete from a list"
    A powered-off VM may be needed once a year. An "orphaned" disk may belong to a backup, a replica, or a VM that another vCenter manages. **Ask the owner, check that a backup can be restored, and wait before you delete.** The **Delete VM(s)** button really deletes them.

| Clean up | Check first |
|---|---|
| Old snapshots | No backup or change is using them |
| VMs that are too big | The busiest time, not the average. Plan the downtime |
| Powered-off VMs | The owner says yes, in writing |
| Orphaned disks | No VM, backup or replica uses them |

## Step 6: Add capacity

- **CPU or memory:** add a host, or more memory in every host
- **vSAN:** add the same amount to each host, or add hosts like the others
- Check licenses, rack space, power, cooling and switch ports

Until it arrives, **stop new VMs** in that cluster, or agree in writing who accepts the risk.

## Verify

- [ ] Every cluster fits with one host missing
- [ ] Each cluster has a date when it runs out
- [ ] The next order date is in the calendar
- [ ] The risks have an owner

## See also

- [Capacity Forecasting](../../products/aria-operations/operations/capacity-forecasting.md)
- [HA admission control](ha-admission-control-breach.md)
- [Add an ESXi host](add-esxi-host-to-cluster.md)
- [Scenarios](index.md)
