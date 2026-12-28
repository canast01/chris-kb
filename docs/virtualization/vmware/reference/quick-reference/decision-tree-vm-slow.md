---
tags:
  - reference
  - vmware
description: "A VM is slow: check processor, memory, disk and network in that order, and where to go next."
---
# Decision Tree: VM Slow

<div class="kb-summary">
A VM is slow. Check four numbers in `esxtop`, and go to the page for the one that is high.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Only one VM?" {shape: diamond}
b: "What do they share?\nHost, datastore, network"
c: "%RDY per vCPU\nabove 5%?" {shape: diamond}
d: "CPU: the host\nis too busy"
e: "Swap or balloon\nabove 0, and it stays?" {shape: diamond}
f: "Memory: the host\nhas too little"
g: "Disk delay much\nhigher than normal?" {shape: diamond}
h: "Storage"
i: "Dropped packets?" {shape: diamond}
j: "Network"
k: "Look inside the\nguest and the app"

a -> b: no
b -> c
a -> c: yes
c -> d: yes
c -> e: no
e -> f: yes
e -> g: no
g -> h: yes
g -> i: no
i -> j: yes
i -> k: no
```

| High number | Go to |
|---|---|
| `%RDY` | [CPU](../../operations/troubleshooting/vm-performance-issue.md#the-vm-is-slow-cpu) |
| `SWR/s`, `SWW/s`, `MCTLSZ` | [Memory](../../operations/troubleshooting/vm-performance-issue.md#the-vm-is-slow-memory) |
| `DAVG/cmd`, `KAVG/cmd` | [Storage latency](decision-tree-storage-latency.md) |
| `%DRPTX`, `%DRPRX` | [Network](decision-tree-network.md) |

**Don't just add processors.** If `%RDY` is high, more virtual processors make it worse.

## See also

- [VM performance checks](vm-performance-checks.md)
- [VM performance is poor](../../topics/scenarios/vm-performance-degraded.md)
