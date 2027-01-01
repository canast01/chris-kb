---
tags:
  - vmware
description: "Find out why storage is slow in vSphere: read esxtop, check paths, vSAN resync and snapshots, and know which team to call."
---
# Storage Latency Troubleshooting (VMware)

<div class="kb-summary">
VMs are slow. Is it the array, the host or the VM?

*Applies to: vSphere 7, 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "esxtop: which\nvalue is high?"
d: "DAVG: array,\npath or disk"
k: "KAVG: queue\nin the host"
o: "None: look\ninside the VM"
a -> d
a -> k
a -> o
```

## 1. Read esxtop

On the host: `esxtop`, then `u` for devices. `v` shows the VMs.

| Column | Time spent in | Look closer |
|---|---|---|
| **DAVG** | Array, switches, paths | Longer than 10 ms for some time |
| **KAVG** | ESXi itself, mostly waiting in the queue | More than 2 ms. Normal is nearly 0 |
| **GAVG** | Both together: what the VM feels | Longer than 10 ms for some time |

These are guides, not limits. Fast flash storage should be **far** below them, and large backup reads take longer. **Compare with a normal day.**

## 2. Who is affected?

| Slow | Look at |
|---|---|
| One VM | Snapshots, its disks, its own load |
| All VMs on one datastore | This LUN or volume, one very busy VM |
| All VMs on one host | Paths, card, cable of this host |
| Everything | Array, switches, vSAN |

## 3. Check

```bash
esxcli storage core path list | grep -c "State: dead"     # must be 0
esxcli storage nmp device list | grep -E "^naa|Path Selection Policy:"
grep -iE "latency|APD|PDL" /var/log/vobd.log | tail
esxcli vsan debug resync summary get                      # only vSAN
```

```powershell
# old and large snapshots
Get-VM | Get-Snapshot | Select-Object VM, Name, Created, @{N='GB';E={[math]::Round($_.SizeGB)}} | Sort-Object Created

# full datastores
Get-Datastore | Select-Object Name, @{N='FreePct';E={[math]::Round(100*$_.FreeSpaceGB/$_.CapacityGB)}} | Sort-Object FreePct
```

## 4. Repair

| Cause | Do |
|---|---|
| Dead path | Check cable, module, zoning and the port on the array |
| Old snapshot | Delete it at a quiet time. That causes load too. **Never cancel it** |
| One very busy VM | Move it, or set an IOPS limit |
| vSAN is copying | Wait. Don't start other maintenance |
| KAVG is high | Too much work for one device: spread VMs over more datastores |
| Backup at the same time | Start fewer jobs together |

**Don't change queue depths on a guess.** Follow the guide of your array vendor.

## Give the storage team

Time, host, name of the device (`naa…`), DAVG and KAVG, and what changed. With it they can compare your numbers with the array.

Sources: [esxtop for storage](https://knowledge.broadcom.com/external/article/344099), [reading esxtop](https://knowledge.broadcom.com/external/article/382249), [KAVG guide](https://blogs.vmware.com/cloud-foundation/2012/05/30/troubleshooting-storage-performance-in-vsphere-part-1-the-basics), [snapshots](https://knowledge.broadcom.com/external/article/318825)

## See also

- [Packet loss](../network-packet-loss/index.md)
- [Snapshots](../snapshot-impact/index.md)
