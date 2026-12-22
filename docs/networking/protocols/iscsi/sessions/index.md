---
tags:
  - networking
description: "iSCSI sessions: check connections, find new or bigger disks, set timeouts for multipathing, and log out without losing data."
---
# iSCSI — Sessions

<div class="kb-summary">
A session is one connection between a server and a target. With two networks, you need at least two sessions, one for each path.

*Applies to: Linux with open-iscsi · Windows Server · VMware ESXi*
</div>

```d2
direction: right

a: "Logged in"
b: "Connection lost\nI/O waits"
c: "I/O moves to\nanother path"

a -> b: "no answer"
b -> a: "reconnected"
b -> c: "timeout ends"
c -> a: "reconnected"
```

---

## Check

```bash
# Linux: list, then details with network card, timeouts and disks
sudo iscsiadm -m session
sudo iscsiadm -m session -P 3
sudo iscsiadm -m session -s            # counters

# ESXi
esxcli iscsi session list
esxcli iscsi session connection list
```

```powershell
# Windows
Get-IscsiSession | Select-Object TargetNodeAddress, InitiatorPortalAddress, IsConnected, IsPersistent
Get-IscsiConnection
```

**Count them:** servers with two paths need sessions from **both** of their addresses. `IsPersistent` must be `True`, or the disk is gone after a restart.

---

## New or bigger disks

```bash
# Linux: ask all sessions for new LUNs and new sizes
sudo iscsiadm -m session --rescan
sudo multipathd resize map <name>      # after a disk was made bigger
```

```powershell
# Windows
Update-HostStorageCache
```

After that, make the partition, volume and file system bigger. A rescan doesn't remove old disks.

---

## Timeouts with multipathing

If a path fails, Linux waits up to **120 seconds** by default before it gives up. With multipathing, this is too long, because a second path is ready.

```ini
# /etc/iscsi/iscsid.conf, for targets that are discovered later
node.session.timeo.replacement_timeout = 15
```

```bash
# For a target that's already known. It counts from the next login
sudo iscsiadm -m node -T <target-iqn> -o update -n node.session.timeo.replacement_timeout -v 15
```

| Setting | With multipathing | One path, or system disk on iSCSI |
|---|---|---|
| `replacement_timeout` | 5 to 20 seconds | Long, 120 seconds or more |

On devices under multipath control, `fast_io_fail_tmo` in `/etc/multipath.conf` wins. Use the values of your storage vendor if there are any.

---

## Log out safely

!!! danger "A logout takes the disks away at once"
    Without a target name, `iscsiadm -m node --logout` ends **all** sessions, perhaps even the one with the system disk. Always give the target and the address.

1. Stop the application, unmount the file system, and release the volume group.
2. Check that nothing uses the disk any more: `lsblk`, `findmnt`, `sudo multipath -ll`.
3. Remove the multipath device: `sudo multipath -f <name>`.
4. Log out from this one target:

```bash
sudo iscsiadm -m node -T <target-iqn> -p <address>:3260 --logout
```

To repair a session, you don't need to log out. It reconnects by itself as soon as the network works.

---

## Sources

- [open-iscsi README](https://github.com/open-iscsi/open-iscsi/blob/master/README), chapter 8: settings for dm-multipath
- Red Hat: [changing how a lost link is handled](https://docs.redhat.com/en/documentation/Red_Hat_Enterprise_Linux/7/html/storage_administration_guide/modifying-link-loss-behavior)

## See also

- [Multipathing](../multipathing/index.md)
- [Troubleshooting](../troubleshooting/index.md)
