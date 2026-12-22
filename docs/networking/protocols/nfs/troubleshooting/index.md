---
tags:
  - networking
  - troubleshooting
search:
  boost: 1.5
description: "Find NFS problems step by step: hanging mounts, access denied, stale file handles and slow shares, without losing data."
---
# NFS Troubleshooting

<div class="kb-summary">
A hanging share normally means that the server or the network is away, and the programs are waiting. If you bring the server back, they go on and lose nothing.

*Applies to: Linux NFS servers and clients · storage systems with NFS*
</div>

## Before you begin

- **One client or all?** All means the server. One means its network, its export entry, or the client itself.
- **Collect:** the output of `nfsstat -m`, the exact error, and the time.
- **Don't end programs or force an unmount yet.** Data that's still in the memory of the client would be lost.

---

## Find the step

```d2
direction: down

a: "Do all clients\nhave the problem?" {shape: diamond}
a1: "Look at the server:\nservice, disk, network"
b: "Is port 2049\nreachable?" {shape: diamond}
b1: "Network or firewall"
c: "What do you see?" {shape: diamond}
c1: "Access denied\nwhile mounting"
c2: "Permission denied\non files"
c3: "Stale file handle"
c4: "Slow"
d1: "Export list"
d2: "User number, root,\ngroups, Kerberos"
d3: "Mount again"
d4: "Network, then\nserver disks"

a -> a1: "Yes"
a -> b: "No"
b -> b1: "No"
b -> c: "Yes"
c -> c1
c -> c2
c -> c3
c -> c4
c1 -> d1
c2 -> d2
c3 -> d3
c4 -> d4
```

```bash
# Client
nc -zv nfs01.example.com 2049
nfsstat -m
sudo dmesg -T | grep -i nfs | tail      # "not responding" and "OK" with times

# Server
systemctl status nfs-server
sudo exportfs -v
sudo ss -tn state established '( sport = :2049 )'
df -h && df -i                          # full disk, or no free inodes
```

## "access denied by server while mounting"

The export list doesn't allow this client, or not with these options.

1. Which address does the server see? With several network cards it may be a different one: `ip route get <server address>` on the client.
2. Compare it with `sudo exportfs -v` on the server. Look at names too: the server has to resolve the address back to the name in the list.
3. Look at the path. With `fsid=0`, version 4 paths start below that folder.
4. Get more detail: `sudo mount -v -t nfs …` on the client, `journalctl -u nfs-mountd` on the server.

"No such file or directory" at the same point means a wrong path, not missing rights.

## "Permission denied" on files

Mounting worked, so the export is fine. Check in this order:

1. Are you root? Then you're "nobody" on the server.
2. Same number on both sides? `id` and `ls -ln`.
3. More than 16 groups? See [Permissions](../permissions/index.md#more-than-16-groups).
4. Does the user have a ticket, if the mount uses Kerberos? `klist`
5. SELinux on the server: `sudo ausearch -m avc -ts recent`

## "Stale file handle"

The file or the file system behind the mount isn't the same any more: it was deleted, restored, or moved to another disk. A normal restart of the server does **not** cause this.

```bash
cd /                                    # leave the folder
sudo umount /mnt/projects
sudo mount /mnt/projects
```

If it comes back after each restart of the server, its file system has no fixed identity. Set `fsid=<number>` in the export.

## Everything waits

1. Find out whether the server comes back. If yes, wait.
2. After it's back, "server … OK" appears in `dmesg`, and programs go on.
3. If it never comes back, follow [Unmount when it hangs](../mounts/index.md#unmount-when-it-hangs).

## Slow

```bash
nfsiostat 5 3 /mnt/projects
```

| You see | Meaning |
|---|---|
| High `avg RTT` | The server or the network is slow |
| Low `avg RTT`, high `avg exe` | Requests wait in the client. `nconnect` may help |
| `retrans` grows | Packets get lost. Look at the network first |

Many small files are always slower than one large file, because each open and close needs an answer from the server. No option changes that. Pack them, or work on a local disk and copy the result.

Test with a file of your own, never with an existing one:

```bash
dd if=/dev/zero of=/mnt/projects/speedtest.$$ bs=1M count=2000 conv=fsync
rm /mnt/projects/speedtest.$$
```

---

## Verify resolution

- Read **and** write a test file as the user who had the problem.
- `nfsstat -m` shows the expected version and options.
- Restart the client in a maintenance window if you changed `/etc/fstab`.

## Sources

- [nfs(5): mount options](https://man7.org/linux/man-pages/man5/nfs.5.html)
- [exports(5)](https://man7.org/linux/man-pages/man5/exports.5.html)

## See also

- [NFS — Known Issues](known-issues.md)
- [Mounts](../mounts/index.md)
