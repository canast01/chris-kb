---
tags:
  - networking
description: "Mount NFS shares on Linux: by hand, at start with /etc/fstab, or on demand with systemd or autofs, and which options are safe to change."
---
# NFS Mounts

<div class="kb-summary">
The default options are good: the client picks the newest version and the largest block size by itself. Add an option only if you know why you need it.

*Applies to: Linux NFS clients (RHEL 9 and 10, Ubuntu 22.04 and later)*
</div>

```d2
direction: down

q1: "Is the share needed\nall the time?" {shape: diamond}
q2: "Can the server start\nwithout it?" {shape: diamond}
q3: "Many shares,\nor one per user?" {shape: diamond}
f1: "fstab"
f2: "fstab with nofail"
sy: "fstab with\nx-systemd.automount"
au: "autofs"

q1 -> q2: "Yes"
q1 -> q3: "No"
q2 -> f1: "No"
q2 -> f2: "Yes"
q3 -> sy: "No"
q3 -> au: "Yes"
```

## By hand

```bash
sudo mkdir -p /mnt/projects
sudo mount -t nfs nfs01.example.com:/srv/projects /mnt/projects
nfsstat -m
sudo umount /mnt/projects
```

## At every start

```text
# /etc/fstab
nfs01.example.com:/srv/projects  /mnt/projects  nfs  defaults,_netdev,nofail  0 0
```

Test the line before you restart, because an error in this file can stop the start:

```bash
sudo findmnt --verify
sudo systemctl daemon-reload
sudo mount -a
findmnt /mnt/projects
```

## On first use

With systemd, the share is only mounted when somebody opens the folder:

```text
nfs01.example.com:/srv/projects  /mnt/projects  nfs  noauto,x-systemd.automount,x-systemd.idle-timeout=600,_netdev  0 0
```

For many shares or home directories, use autofs:

```text
# /etc/auto.master.d/home.autofs
/home  /etc/auto.home  --timeout=600

# /etc/auto.home : one line for all users
*  -rw  nfs01.example.com:/srv/home/&
```

```bash
sudo systemctl enable --now autofs
```

## Options

| Option | Meaning | Advice |
|---|---|---|
| `hard` | Waits until the server is back | Default. Keep it |
| `soft`, `softerr` | Gives up with an error after a while | Only for data that you just read |
| `vers=4.2` | Fixed version | Leave it out, and the client starts with 4.2 and goes down |
| `rsize`, `wsize` | Block size | Leave them out. Client and server agree on the largest one |
| `nconnect=8` | Several TCP connections, up to 16 | Helps with a lot of parallel traffic. Test it |
| `noatime` | Doesn't do much with NFS | Leave it out |
| `sync` | Each write waits for the server | Very slow. Rarely necessary |
| `_netdev` | Waits for the network | Use it in fstab |
| `nofail` | The start goes on without it | Use it if the server can run without the share |
| `intr` | Nothing. Ignored since kernel 2.6.25 | Remove it |

!!! danger "soft can damage files"
    When `soft` gives up in the middle of a write, the program gets an error that many don't handle. The file is then incomplete, and nobody notices. Use `hard` for everything that you write to.

The mount option `async` is the default and is **safe**. It isn't the same as the `async` export option, which can lose data.

## Unmount when it hangs

1. Is the server coming back? Then **wait**. Programs go on by themselves and lose nothing.
2. If not, find the programs: `sudo lsof -N` can hang too, so try `ps -eo pid,stat,wchan:30,cmd | grep ' D'`.
3. As a last step: `sudo umount -f /mnt/projects`, and then `sudo umount -l /mnt/projects`.

!!! warning
    `umount -l` only hides the folder. Programs with open files go on waiting, and data that isn't written yet can be lost. Plan a restart after that.

## Sources

- [nfs(5): mount options](https://man7.org/linux/man-pages/man5/nfs.5.html)
- [systemd.mount(5)](https://man7.org/linux/man-pages/man5/systemd.mount.5.html)

## See also

- [Exports](../exports/index.md)
- [NFS Troubleshooting](../troubleshooting/index.md)
