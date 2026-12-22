---
tags:
  - troubleshooting
  - nfs
  - networking
  - known-issues
description: "Common NFS problems with cause and solution: mounts at start, showmount errors, nobody files, group limits, locks and slow writing."
---
# NFS — Known Issues

<div class="kb-summary">
Common NFS problems, each with its cause and solution. For an unknown cause, start with [NFS Troubleshooting](index.md).

*Applies to: Linux NFS servers and clients · VMware ESXi as a client*
</div>

```d2
direction: right

m: "Mounting"
p: "Rights"
r: "After a restart"
s: "Speed"
e: "Export list,\npath, firewall"
u: "Numbers, root,\ngroups"
f: "fstab, fsid,\nlocks"
n: "Network,\nsmall files, sync"

m -> e
p -> u
r -> f
s -> n
```

## Before you begin

- Look at the server first if several clients have the problem.
- Never use the export option `async` to solve a speed problem. It can lose data.

---

## Mounting

| Problem | Cause | Solution |
|---|---|---|
| `showmount -e` fails, but mounting works | The server only offers version 4 | Normal. Use `exportfs -v` on the server |
| "No route to host", but ping works | A firewall refuses the port | Open TCP 2049 |
| Version 3 hangs, version 4 works | The helper ports are blocked | Use version 4, or [fixed ports](../versions/index.md#if-you-need-version-3-through-a-firewall) |
| "Protocol not supported" | The server doesn't offer this version | Remove `vers=`, or turn the version on |
| Everyone can write | A space before the bracket in `/etc/exports` | [Remove it](../exports/index.md#format) |

---

## Rights

| Problem | Cause | Solution |
|---|---|---|
| root can't write | `root_squash` | Write as a normal user |
| Denied in some folders only | More than 16 groups | [`manage-gids`](../permissions/index.md#more-than-16-groups) |
| Files belong to the wrong person | Different numbers on both sides | Use a central directory |
| Kerberos fails for everyone | Clocks differ by more than 5 minutes, or the key for `nfs/` is missing | Check the time, then `klist -k` |

---

## After a restart

| Problem | Cause | Solution |
|---|---|---|
| Client stops at start | The share in fstab can't be reached | Add `nofail`, or mount it on first use |
| Stale file handle after each restart of the server | No fixed identity | `fsid=<number>` in the export |
| Programs hang for about 90 seconds | Version 4 clients get their locks back | Wait |
| A program says the file is locked | An old version 3 lock | Restart the client that had it. Better: use version 4 |

---

## Speed

| Problem | Cause | Solution |
|---|---|---|
| Many small files are slow | Each one needs several answers | Pack them, or work locally |
| Writing is slow, reading is fast | The server waits for its disks | Faster disks or a protected write cache in the server |
| Slow only since `sync` was added to the mount | Each write waits | Remove the mount option |
| `ls` in a huge folder takes minutes | Hundreds of thousands of files in one folder | Use subfolders |

## See also

- [NFS Troubleshooting](index.md)
- [Permissions](../permissions/index.md)
