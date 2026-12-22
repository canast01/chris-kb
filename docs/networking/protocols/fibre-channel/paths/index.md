---
tags:
  - networking
description: "Check storage paths on Linux, Windows and ESXi: how many there should be, what the states mean, path policies, and a safe rescan after a change."
---
# FC Paths

<div class="kb-summary">
A path is one way from a server port through the fabric to a storage port. Count the paths before and after every change, on every server.

*Applies to: Linux with multipath-tools · Windows Server with MPIO · VMware ESXi 8*
</div>

---

## How many should there be?

**Paths = server ports × storage ports that each one can reach.**

```d2
direction: right

a: "HBA 1"
b: "HBA 2"
c1a: "Controller 1, port A"
c2a: "Controller 2, port A"
c1b: "Controller 1, port B"
c2b: "Controller 2, port B"

a -> c1a: "fabric A"
a -> c2a: "fabric A"
b -> c1b: "fabric B"
b -> c2b: "fabric B"
```

Here, 2 × 2 = **4 paths**, two in each fabric. That's a good number. Many more paths only make a failover slower.

---

## Check them

```bash
# Linux
multipath -ll
multipathd show paths format "%w %d %t %o %s"

# ESXi
esxcli storage nmp device list            # policy for each device
esxcli storage core path list | grep -E "^ +State:" | sort | uniq -c
```

```powershell
# Windows: all disks, then the paths of disk 0
mpclaim -s -d
mpclaim -s -d 0
```

| State | Meaning |
|---|---|
| Active, optimized | Used for data |
| Active, not optimized | Works, but goes through the other controller. Normal for ALUA storage, only used if needed |
| Standby | Ready, but not used now |
| Dead, failed, faulty | Broken |

So on many systems, only **half** of the paths carry data. That's not an error.

---

## Path policy

**Use what the storage vendor recommends.** It's usually set automatically.

| System | Usual policy |
|---|---|
| Linux | `service-time 0`, grouped by priority. Built-in values fit most storage systems |
| Windows | Round robin, with subset on ALUA storage |
| ESXi | `VMW_PSP_RR` (round robin) for most systems |

---

## After a change: rescan

```bash
# Linux: look for new disks on all adapters, without a restart
sudo rescan-scsi-bus.sh

# ESXi
esxcli storage core adapter rescan --all
```

```powershell
# Windows
Update-HostStorageCache
```

`rescan-scsi-bus.sh` is in the package `sg3_utils`. Don't use its options for **removing** disks during normal work.

---

## Remove a disk safely

1. Stop the application, unmount the file system, and remove it from the volume group or datastore.
2. Take it away from the **server** first. On ESXi, use **Unmount** and **Detach**. On Linux, remove the multipath device and then each path, as described in the storage guide of your distribution (*Removing storage devices* at Red Hat).
3. Only then remove it on the storage system.

The other way round, the server keeps asking for a disk that's gone. ESXi hosts can become very slow then.

---

## Common problems

| Problem | Cause |
|---|---|
| Half of the paths are missing | One fabric: zone, cable, or HBA port |
| Paths come and go | Bad optic or cable. Look at the [counters](../troubleshooting/index.md#read-the-counters) |
| All paths are dead | The storage was removed, or both fabrics were changed at once |
| Paths fine, but no disk | The volume isn't assigned to the server |
| Two disks instead of one | Multipathing is off, or doesn't know the storage. **Don't write to them** |

---

## Sources

- Red Hat: [configuring device mapper multipath](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_device_mapper_multipath/index)
- Microsoft: [MPIO troubleshooting](https://learn.microsoft.com/troubleshoot/windows-server/backup-and-storage/windows-server-mpio-troubleshooting)

## See also

- [Zoning](../zoning/index.md)
- [iSCSI Multipathing](../../iscsi/multipathing/index.md)
