---
tags:
  - troubleshooting
search:
  boost: 1.5
description: "Where to start with a storage problem: how many hosts are affected, safe checks on Linux, VMware and the array, and when to stop."
---
# Storage — Troubleshooting

<div class="kb-summary">
Where to start with a storage problem, which checks are safe, and when to stop and get help.

*Applies to: Linux, VMware ESXi, Pure, Dell PowerMax, NetApp ONTAP*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="replication-failures/"><strong>Replication Failures</strong><span>Storage replication failure diagnosis — lag thresholds, link state, and consistency group checks.</span></a>
<a class="kb-card" href="storage-latency/"><strong>Storage Latency</strong><span>Storage latency troubleshooting — array queue depth, fabric congestion, and host-side I/O analysis.</span></a>
</div>

!!! danger "Check first, change later"
    Don't restart arrays, remove LUNs, repair a file system, or fail over or resume replication just to see if it helps. **You could lose data.**

```d2
direction: down
q1: "How many hosts have the problem?" {shape: diamond}
host: "One: check that host, its cable and HBA"
q2: "Do they use the same array?" {shape: diamond}
arr: "Check the array and its alerts"
net: "Check the switches they share"
chg: "What changed just before it started?"
q1 -> host: "One"
q1 -> q2: "Many"
q2 -> arr: "Yes"
q2 -> net: "No"
host -> chg
arr -> chg
net -> chg
```

## Start Here

| What you see | Often caused by | Check first |
|---|---|---|
| VMware: **All Paths Down** (APD) | A switch, cable or array fault. The host expects the storage to come back | The array and switches |
| VMware: **Permanent Device Loss** (PDL) | The LUN was removed, its ID changed, or the hardware failed | Ask the storage team what changed |
| Linux: some paths failed | A cable, port, zoning or switch | `sudo multipath -ll` |
| Slow storage | A busy array, a failed path or a busy host | [Storage Latency](storage-latency/index.md) |
| Replication is falling behind | More writes than the link can carry | [Replication Failures](replication-failures/index.md) |
| A file system became read-only | The kernel saw write errors | The kernel log. **Don't run a repair yet** |
| Snapshots fail | No space, a limit or a schedule clash | The array's alerts |

## Linux Checks

These only read:

```bash
sudo multipath -ll                 # are all paths active and ready?
lsblk                              # are the disks there?
sudo journalctl -k --since "1 hour ago" | grep -iE "i/o error|failed path|read-only|reset"
iostat -xz 1 5                     # how long each request takes
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Compare the times with **what's normal for that server**. There isn't one limit that suits every system.

If a file system is read-only, fix the storage path first. Then get the data owner's approval, and have a good backup, before any repair.

## VMware: Lost Storage

| | All Paths Down (APD) | Permanent Device Loss (PDL) |
|---|---|---|
| **What the host knows** | It can't reach the storage, and doesn't know why | The array said the device is gone |
| **What the host does** | Keeps trying. After 140 seconds by default, it stops all except virtual machine requests | Stops using the device |
| **Where to fix it** | **On the array or the network**, not on the host | With the storage team |

These only read:

```bash
esxcli storage core path list | grep -E "Runtime Name:|State:"
grep -iE "APD|PDL|permanently inaccessible" /var/log/vmkernel.log | tail -20
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

**After an APD:** fix the array or network first. Then rescan the storage, and check each virtual machine. Broadcom says there's no clean way to recover a host from this, and that affected hosts **may need a restart**.

**After a PDL:** if the LUN was removed by mistake, **stop and ask the storage team** whether it can be brought back. If it's gone for good, Broadcom's steps are to power off and unregister the virtual machines, unmount the datastore, and rescan every host.

See [Datastore Inaccessible](../../virtualization/vmware/operations/troubleshooting/datastore-inaccessible.md).

## Array Checks

These only read. Use an account that can't make changes.

```text
# Pure FlashArray
purealert list
purearray list --controller
purepod list

# Dell PowerMax
symcfg list -dir all -sid <SymmID>
symevent list -sid <SymmID> -start <hh:mm> -end <hh:mm> -v

# NetApp ONTAP
system health alert show
storage aggregate show -state !online
volume show -state !online
snapmirror show -healthy false
```

An empty answer can mean "no problems", or that the command failed. **Check for an error message.**

## Before You Call the Vendor

- When it started, with the time zone
- Which hosts, LUNs and applications are affected
- What changed in the last day
- The array's serial number and software version
- The output of the checks above. **Check it for secrets before you share it**

## Verify

- Every host has all its paths, not just one
- The array has no open alerts about the problem
- Replication has caught up, and the last backup worked
- The application owner agrees that it's working

## See also

- [Storage — Known Issues](known-issues.md)
- [PowerMax — Common Issues](../products/dell/powermax/troubleshooting/common-issues.md)
- [ONTAP — Common Issues](../products/netapp/ontap/troubleshooting/common-issues.md)
- [FlashArray — Common Issues](../products/pure/flasharray/troubleshooting/common-issues.md)
