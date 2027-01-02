---
tags:
  - troubleshooting
  - vmware
  - vsan
  - vsphere-8
description: "vSAN shows an error? Find out if data is missing, and fix the usual problems: objects, disks, network, repair and space."
---
# vSAN — Common Issues

<div class="kb-summary">
First find out if data is missing. Then look for the cause.

*Applies to: vSAN 9.x and vSAN 8.0 U3*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "Object health:\ninaccessible?" {shape: diamond}
a: "VMs can't work.\nStart at step 1"
b: "Data is there.\nFind the cause"
q -> a: "yes"
q -> b: "no"
```
## Before you begin

- **Access:** the vSphere Client. For the commands, SSH to one host of the cluster
- **Best tool:** cluster → **Monitor → vSAN → Skyline Health**. Each red line has a *Troubleshoot* button

!!! danger "Until you know the cause"
    - Don't restart more hosts, and don't put them in maintenance mode
    - Don't remove disks, disk groups or components
    - Each of these can take away the last copy of the data

## Is Data Missing?

```bash
esxcli vsan debug object health summary get
```

| You see | Means | Do this |
|---|---|---|
| `healthy` | all is good | |
| `reduced-availability-with-no-rebuild-delay-timer` | a copy is gone. vSAN waits 60 minutes, in case the host comes back | bring the host back |
| `reduced-availability-with-active-rebuild` | repair is running | wait |
| `reduced-availability-with-no-rebuild` | vSAN **can't** repair | [see below](#vsan-doesnt-repair) |
| `inaccessible` | too many copies are gone. **The VMs can't work** | step 1 |

## Objects Are Inaccessible

1. Is a host down, or in maintenance mode? **Bring it back.** That's usually the quickest way.
2. Is the network split? See [the next part](#hosts-dont-see-each-other).
3. Did disks fail on several hosts? **Leave them in**, and open a case with severity 1.
4. In Skyline Health, *Purge inaccessible VM Swap Objects* is safe. Those are only swap files.

Something is left? [Open a case](escalation.md). Don't delete anything yourself. Sources: [KB 389599](https://knowledge.broadcom.com/external/article/389599), [KB 326929](https://knowledge.broadcom.com/external/article/326929).

## Hosts Don't See Each Other

Skyline Health shows *vSAN Cluster Partition*.

```bash
# The member count must be the same as the number of hosts
esxcli vsan cluster get
# Must show all OTHER hosts
esxcli vsan cluster unicastagent list
# Which vmk does vSAN use?
esxcli vsan network list
vmkping -I <vmk> <vsan-address-of-another-host>
# Only with MTU 9000
vmkping -I <vmk> -d -s 8972 <vsan-address-of-another-host>
```

| Result | Often the reason |
|---|---|
| No ping at all | wrong VLAN on the switch, cable, or a bad network card |
| Small ping works, large doesn't | MTU isn't the same everywhere |
| Ping works, a host is missing in the list | wrong setup of the cluster. Open a case, and don't run `cluster leave` |

More: [KB 326954](https://knowledge.broadcom.com/external/article/326954).

## vSAN Doesn't Repair

- **Less than 60 minutes ago?** vSAN still waits. If the host won't come back: Skyline Health → *vSAN object health* → *Repair objects immediately*
- **Too few hosts?** A RAID-6 needs 6 hosts. With exactly 6 and one down, nothing can be repaired
- **Too little space?** See [Design Standards](../architecture/design-standards.md#free-space)

## The Repair Is Slow

```bash
esxcli vsan debug resync summary get
esxcli vsan resync throttle get
```

Is the throttle **not 0**? Somebody set a limit. vSAN controls the speed itself, so take it away on each host:

```bash
esxcli vsan resync throttle set --level=0
```

A shorter waiting time than 60 minutes **doesn't** make a running repair faster ([KB 445909](https://knowledge.broadcom.com/external/article/445909)).

## A Disk Failed

```bash
esxcli vsan debug disk list         # health of each disk
esxcli vsan storage list            # OSA
esxcli vsan storagepool list        # ESA
grep -iE "error|fail" /var/log/vmkernel.log | grep -i naa | tail -30
```

1. Find the disk by its **serial number**, and switch on its light in the vSphere Client.
2. Is all data healthy, apart from this disk? If not, wait for the repair.
3. Replace it: [Procedures](../operations/procedures.md).

**With OSA,** a broken cache disk takes the whole disk group with it. With deduplication, every broken disk does.

## VMs Are Slow

1. Is a repair running? Then wait, or [look at it](#the-repair-is-slow).
2. Cluster → **Monitor → vSAN → Performance**: is *Congestion* more than 0? Which host is slower than the others?
3. Is it only one VM? Look at the VM first.
4. Test the network: Skyline Health → *Network*. Lost packets slow down everything.

## Too Full

- Delete old snapshots. This PowerCLI line only shows them:

```powershell
Get-VM | Get-Snapshot | Sort-Object SizeGB -Descending | Select-Object VM, Name, SizeGB, Created -First 20
```

- Is space free in the VM, but not in vSAN? Turn on [TRIM/UNMAP](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/increasing-space-efficiency-in-a-vsan-cluster/reclaiming-stroage-space-in-vsan-with-scsi-unmap.html)
- Otherwise add disks or hosts. **Don't** lower the protection to win space

## Verify resolution

- No red line in Skyline Health
- All objects are `healthy`, and no repair is running
- The VMs work

## See also

- [vSAN — Diagnostics](diagnostics.md)
- [vSAN — Escalation](escalation.md)
- [vSAN Disk Failure, step by step](../../../topics/scenarios/vsan-disk-component-failure.md)
