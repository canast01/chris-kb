---
tags:
  - scenarios
  - vmware
description: "VMs fight for processor time or memory on a host: how to see it, how to relieve it now, and how to prevent it."
---
# VM CPU and Memory Contention

<div class="kb-summary">
The host has too little CPU or memory for its VMs. Relieve it now, then size the VMs correctly.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

ESXi can promise the VMs more than it has. That's normal. It becomes a problem when they all want it **at the same time**.

```d2
direction: down

a: "VMs on a host are slow"
b: "Limit on the VM or\nresource pool?" {shape: diamond}
c: "Remove the limit"
d: "Other hosts\nhave room?" {shape: diamond}
e: "Move VMs, or apply\nthe DRS advice"
f: "Switch off VMs that\nare not needed"
g: "Then: right size,\nor add hosts"

a -> b
b -> c: yes
b -> d: no
d -> e: yes
d -> f: no
c -> g
e -> g
f -> g
```

## What ESXi does when memory gets short

| Order | Method | For the VM |
|---|---|---|
| 1 | Shares equal memory pages | Not noticeable |
| 2 | **Balloon:** asks the guest to give memory back. Needs VMware Tools | Often fine. Slow if the guest needs it |
| 3 | **Compresses** memory | Slower |
| 4 | **Swaps** to disk | **Very slow** |

## Step 1: Look

SSH to the host, start `esxtop`, and press `m`:

| Column | Meaning |
|---|---|
| `MCTLSZ` | MB taken back by the balloon |
| `SWCUR` | MB that are swapped. Can be **left over** from an earlier problem |
| `SWR/s`, `SWW/s` | Swapping **now**. This is what hurts |

Press `c` for the processor:

| Column | Meaning |
|---|---|
| `%RDY` | Waited for a processor. Divide by the number of vCPUs: below 5% is normal ([KB 304594](https://knowledge.broadcom.com/external/article/304594)), above 10% is too long ([KB 308290](https://knowledge.broadcom.com/external/article/308290)) |
| `%MLMTD` | Waited because of a **limit** |
| `%CSTP` | Waited because the VM has several vCPUs that must run together |

Or for all VMs that run, with PowerCLI:

```powershell
$vms = Get-VM | Where-Object { $_.PowerState -eq 'PoweredOn' }
$vms | ForEach-Object {
  $q = $_.ExtensionData.Summary.QuickStats
  [pscustomobject]@{ VM=$_.Name; Host=$_.VMHost.Name; BalloonMB=$q.BalloonedMemory; SwappedMB=$q.SwappedMemory }
} | Where-Object { $_.BalloonMB -gt 0 -or $_.SwappedMB -gt 0 } | Sort-Object SwappedMB -Descending
```

## Step 2: Is there a limit?

A forgotten limit makes a VM swap on a host that has **plenty** of free memory. So check it first:

```powershell
Get-VM | Get-VMResourceConfiguration |
  Where-Object { $_.MemLimitGB -ne -1 -or $_.CpuLimitMhz -ne -1 } |
  Select-Object VM, MemLimitGB, CpuLimitMhz
```

Check the resource pools too. Ask why the limit exists before you remove it.

## Step 3: Relieve it now

1. **DRS:** open **Cluster → Monitor → vSphere DRS → Recommendations**, and apply them.
2. **Without DRS,** move VMs with vMotion to a host with more free resources.
3. **No host has room:** ask the owners which VMs can be shut down.

Is a host missing, or in maintenance mode? Then bring it back first. That may be the whole cause.

Moving a VM doesn't always clear old swap at once. If `SWCUR` stays, but `SWR/s` is 0, the VM isn't suffering now.

!!! danger "Don't"
    - **Don't switch off HA admission control** to make room. Then VMs may not start after a host failure
    - **Don't reserve memory for every VM.** Then DRS and HA have no room to work
    - **Don't suspend VMs** without the owner. Databases and clusters can break

## Step 4: Right size

Use numbers from at least a **full month**, so that you see the busy days. Ask the owner about year-end too.

| VM has | Do this |
|---|---|
| Too many vCPUs | Reduce them. The VM can even get **faster** |
| Too much memory | Reduce it, but look **inside the guest** first. The *active* memory in vSphere is only an estimate, and databases use memory as a cache |
| A really important workload | Reserve memory for this VM only |

Reducing needs a power-off, so plan a window. To reserve memory:

```powershell
Get-VM '<vm>' | Get-VMResourceConfiguration | Set-VMResourceConfiguration -MemReservationGB <gb>
```

## Verify

- [ ] `SWR/s` and `SWW/s` are 0
- [ ] `%RDY` for each vCPU is below 5%, also at the busy time
- [ ] The cluster can still lose one host: [HA admission control](ha-admission-control-breach.md)
- [ ] The users agree that it's fast again

## Prevent it

- DRS on *Fully Automated*
- No limits, unless there is a written reason
- VMware Tools on every VM
- [Capacity planning](capacity-planning.md) every quarter

Source for the columns: "Performance Monitoring Utilities: resxtop and esxtop" in the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf).

## See also

- [VM performance degraded](vm-performance-degraded.md)
- [VM Performance](../../operations/troubleshooting/vm-performance-issue.md)
- [HA admission control](ha-admission-control-breach.md)
- [Scenarios](index.md)
