---
tags:
  - vmware
description: "Is a VM slow because others take its CPU, memory, storage or network? The values to look at in esxtop, with Broadcom guides and what to do."
---
# Resource Contention Modeling

<div class="kb-summary">
A VM is slow. Does it have to wait for something?

*Applies to: vSphere 7, 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "VM is slow"
b: "Waits for CPU?\n%RDY"
c: "Memory taken away?\nSWR/s, MCTLSZ"
d: "Waits for storage?\nGAVG"
e: "Loses packets?\n%DRPRX"
f: "Look inside the VM"
a -> b
b -> c: "no"
c -> d: "no"
d -> e: "no"
e -> f: "no"
```

## The values

Start `esxtop` on the host, then press the key.

| Key | Column | Look closer from | Means |
|---|---|---|---|
| `c` | **%RDY** | 5% **for each processor**; 10% is noticeable | VM is ready, but no processor is free |
| `c` | %CSTP | 3% | VM has too many processors |
| `c` | %MLMTD | above 0 | Someone has set a CPU **limit** |
| `m` | **SWR/s** | above 0 | Host reads memory from disk. Very slow |
| `m` | MCTLSZ | above 0 | Host takes memory back from the VM |
| `u` | DAVG, KAVG | [Storage latency](../storage-latency-troubleshooting/index.md) | Storage or queue |
| `n` | %DRPTX, %DRPRX | above 0 | Lost packets |

**%RDY is a sum.** A VM with 4 processors and 20% has 5% each. Press `e` and type the group number to see each processor.

High ready time alone isn't a problem. It counts only **if the VM is really slow**.

## From vCenter

The chart shows milliseconds, not percent. In the real-time chart, one point is 20 seconds:

**percent = milliseconds ÷ 20,000 × 100 ÷ number of processors**

```powershell
# waiting time for each running VM, average of the last 5 minutes
Get-VM | Where-Object PowerState -eq 'PoweredOn' | ForEach-Object {
  $ms = (Get-Stat -Entity $_ -Stat cpu.ready.summation -Realtime -MaxSamples 15 -ErrorAction SilentlyContinue |
    Where-Object Instance -eq '' | Measure-Object Value -Average).Average
  [pscustomobject]@{ VM = $_.Name; Cpus = $_.NumCpu; ReadyPct = [math]::Round($ms / 20000 * 100 / $_.NumCpu, 1) }
} | Sort-Object ReadyPct -Descending | Select-Object -First 20

# limits that somebody has set. Often forgotten
Get-VM | Get-VMResourceConfiguration |
  Where-Object { $_.CpuLimitMhz -ne -1 -or $_.MemLimitGB -ne -1 } |
  Select-Object VM, CpuLimitMhz, MemLimitGB
```

## What to do

| Cause | Do |
|---|---|
| Limit is set | Remove it, if nobody needs it |
| VM has many processors and uses few | Take some away. That often makes it **faster** |
| One host is full, others aren't | Check DRS: is it fully automated? |
| All hosts are full | Add a host, or move VMs |
| Memory is short | Give VMs only what they use, or add memory |

Sources: [esxtop values](https://knowledge.broadcom.com/external/article/308290), [size of VMs](https://knowledge.broadcom.com/external/article/438023), [ready time in charts](https://knowledge.broadcom.com/external/article/387750), [limits](https://knowledge.broadcom.com/external/article/326270)

## See also

- [Storage latency](../storage-latency-troubleshooting/index.md)
- [DRS and vMotion](../drs-vmotion-behavior/index.md)
