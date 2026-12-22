---
tags:
  - networking
description: "NFS exports explained: the format of /etc/exports, the options that matter, the space that opens a share to everyone, and how to apply changes."
---
# NFS Exports

<div class="kb-summary">
The file `/etc/exports` says which folder is shared, with whom, and how. Apply a change with `exportfs -ra`. You don't have to restart the server.

*Applies to: Linux NFS servers (RHEL 9 and 10, Ubuntu 22.04 and later)*
</div>

```d2
direction: right

f: "/etc/exports\nand /etc/exports.d/*.exports"
e: "exportfs -ra"
k: "Active list\nin the kernel"
v: "exportfs -v\nshows what is active"
c: "Client request"

f -> e -> k
k -> v
c -> k: "allowed?"
```

## Format

```text
# folder          client(options)            another client(options)
/srv/projects     192.168.10.0/24(rw,sync)
/srv/software     192.168.10.0/24(ro)        build01.example.com(rw)
```

!!! danger "No space before the bracket"
    `/srv/projects host1 (rw)` means something else: `host1` gets the default options, and **everyone** gets `rw`. The right form is `host1(rw)`. After each change, look for `<world>` in the output of `exportfs -v`.

A client can be a name, an IP address, a network such as `192.168.10.0/24`, or a pattern such as `*.example.com`. If several entries fit, a single host wins over a network, and a network wins over a pattern.

## Options

| Option | Meaning | Default |
|---|---|---|
| `ro` / `rw` | Read only, or read and write | `ro` |
| `sync` / `async` | Answer after, or before the data is on disk | `sync` |
| `root_squash` / `no_root_squash` | root of the client becomes "nobody", or stays root | `root_squash` |
| `all_squash` | Every user becomes "nobody" | off |
| `anonuid=`, `anongid=` | Another number instead of "nobody" | 65534 |
| `no_subtree_check` | No check whether a file is still below the shared folder | on |
| `sec=krb5p` | Kerberos is required. See [Permissions](../permissions/index.md#kerberos) | `sec=sys` |
| `fsid=<number>` | Fixed identity of the export | from the file system |

!!! danger "async loses data"
    With `async`, the server says "saved" before the data is on disk. After a crash, files can be lost or damaged, and the program doesn't notice. Never use it for data that you can't create again.

!!! warning "no_root_squash"
    It makes root on the client root on the share. That person can place a program there that gives root rights on the server. Only allow it for single, trusted hosts, such as a backup server.

## Apply and check

```bash
sudo cp -p /etc/exports /etc/exports.bak
sudo exportfs -ra          # read the files again
sudo exportfs -v           # active list with ALL options
```

`exportfs -ra` prints an error for a line that it doesn't understand. Read its output, then compare with `exportfs -v`.

To remove one export: delete the line, then run `exportfs -ra`. Clients that still use it get errors, so unmount there first.

## Share only what you mean to share

- **Give each share its own file system.** If you share only a subfolder, a client can guess its way to other files of the same file system.
- **A file system below a share** isn't included by itself. In version 4 it appears if you export it too. `crossmnt` on the parent includes all of them, wanted or not.
- **Version 4 needs no special root export.** Older instructions with `fsid=0` and bind mounts aren't necessary any more. With `fsid=0`, the path on the client changes too, which is a common reason for "No such file or directory".

## Example: everyone writes as one user

Useful for a drop folder:

```bash
sudo useradd --system --shell /sbin/nologin dropbox
id dropbox                                  # for example uid=987, gid=984
sudo chown dropbox:dropbox /srv/drop
# /etc/exports
# /srv/drop 192.168.10.0/24(rw,sync,all_squash,anonuid=987,anongid=984)
```

## Sources

- [exports(5)](https://man7.org/linux/man-pages/man5/exports.5.html)

## See also

- [Mounts](../mounts/index.md)
- [Permissions](../permissions/index.md)
