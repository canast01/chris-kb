---
tags:
  - troubleshooting
  - linux
search:
  boost: 1.5
description: "Linux error messages and what to do: boot, disk, LVM, network, SSH and service errors, with safe first steps."
---
# Linux — Error Messages

<div class="kb-summary">
Look up a Linux error message, what it means, and the safe first step.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
e: "Error message"
q: "When?" {shape: diamond}
b: "Boot"
d: "Disks"
n: "Network\nand SSH"
s: "Services"
e -> q
q -> b
q -> d
q -> n
q -> s
```

These are common messages, not bugs of one version. For real bugs, search the [Red Hat](https://access.redhat.com/) or [Ubuntu](https://bugs.launchpad.net/ubuntu) lists with your exact version.

## Before you begin

- Collect facts first: `journalctl -b -p err` and `journalctl -k -b`.
- Before you change `/etc/fstab`, the boot loader or a disk, **take a backup or a snapshot**, and have console access.
- **A server with disk errors isn't a place for experiments.** Copy the data first.

## Boot

| Message | Meaning | First step |
|---|---|---|
| `A start job is running for ...` | systemd waits for a disk, a mount or a service | Wait for the time limit shown. Then find the unit's name in `journalctl -b` |
| `You are in emergency mode` | Often a wrong line in `/etc/fstab` | Sign in as root, run `journalctl -xb`, fix the line, check with `findmnt --verify`, then `systemctl reboot` |
| `dracut-initqueue timeout` | The start system can't find the root disk | Check that the disk or LUN is visible. Was the storage, driver or disk ID changed? |
| `Kernel panic - not syncing: VFS: Unable to mount root fs` | The kernel can't read the root disk, often after an update | Start the **previous kernel** from the boot menu, then rebuild the initramfs |

For a disk that the server can start without, use `nofail` in `/etc/fstab`. For a network disk, add `_netdev`:

```text
UUID=<uuid>  /data  xfs  defaults,nofail,_netdev  0 0
```

**With `nofail`, the server also starts when the disk is missing.** An app may then write into the empty folder, so make the app's service depend on the mount (`RequiresMountsFor=/data`).

## Disks and file systems

| Message | Meaning | First step |
|---|---|---|
| `Input/output error` | The disk, the path or the storage failed | Read `journalctl -k`, then check the storage. **Don't repair the file system before the disk is healthy** |
| `Read-only file system` | Linux protected the data after an error | The same. Don't just mount it writable again |
| `No space left on device`, but `df -h` shows space | No inodes left (too many small files) | `df -i`, then find the folder with many files |
| `Structure needs cleaning` | XFS found damage | Stop the app, unmount, and run `xfs_repair -n`, which only checks |
| `target is busy` | A program uses the mount | `fuser -vm /data` shows which one |

**Never repair a mounted file system.** For XFS, `xfs_repair -L` throws away the last changes. Use it only when support tells you to, or after you have a copy.

### LVM volume group isn't active

```bash
sudo pvs; sudo vgs; sudo lvs -a     # only read
```

If all disks are there, activate it:

```bash
sudo vgchange -ay <vg_name>
```

If a disk is **missing**, find out why before you do anything else. Don't use `vgreduce --removemissing` to make the message go away, because it can remove the volumes on that disk.

## Network and SSH

| Message | Meaning | First step |
|---|---|---|
| `Permission denied (publickey)` | The server didn't accept your key | See below |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | The server has a new key: it was rebuilt, **or someone is in between** | Ask the server's owner and compare the key. Only then `ssh-keygen -R <name>` |
| `Connection refused` | You reached the server, but nothing listens there | Is `sshd` running, and on which port? |
| `Connection timed out` | No answer at all | Firewall, routing, or the server is down |
| `No route to host` | No path, or a firewall refused it | `ip route`, then the firewall |
| Device shows `unmanaged` in `nmcli device` | NetworkManager was told to leave it alone | On Ubuntu Server that's often normal, because netplan can use `systemd-networkd`. On RHEL, look for `unmanaged-devices` in `/etc/NetworkManager/` |

### The key isn't accepted

On the server, from the console or another session:

```bash
sudo journalctl -u sshd -u ssh -n 30 --no-pager     # the reason is usually here
sudo ls -ld ~user ~user/.ssh ~user/.ssh/authorized_keys
```

Replace `user` with the account's name. **The home folder, `.ssh` and the file must not be writable by others**, or `sshd` ignores the key. The usual values:

```bash
sudo chmod go-w ~user
sudo chmod 700 ~user/.ssh
sudo chmod 600 ~user/.ssh/authorized_keys
sudo chown -R user: ~user/.ssh
sudo restorecon -Rv ~user/.ssh       # only RHEL and Rocky (SELinux)
```

**Keep your working session open** until a new sign-in works.

## Services

| Message | Meaning | First step |
|---|---|---|
| `Failed with result 'exit-code'` | The program ended with an error | `journalctl -u <name> -b`. The real reason is in the lines above |
| `Failed with result 'timeout'` | It didn't report "ready" in time | Is it slow, or waiting for something? Raise `TimeoutStartSec` only if it's really just slow |
| `Failed with result 'oom-kill'` | It used too much memory | Find out why it grew. Then its limit, or more memory |
| `Start request repeated too quickly` | It failed again and again, so systemd stopped trying | Fix the cause, then `systemctl reset-failed <name>` and start it |
| `Address already in use` | Another program has the port | `sudo ss -tlnp` shows which one |
| `status=203/EXEC` | systemd can't run the program | Wrong path, no execute permission, or SELinux |

After you change a unit file, run `sudo systemctl daemon-reload`.

## Verify

```bash
findmnt --verify                         # no errors in /etc/fstab
systemctl --failed                       # 0 loaded units
journalctl -b -p err --no-pager | tail   # nothing new
```

For a boot problem, it's fixed only when the server **restarts cleanly**. Plan that restart now, not during the next incident.

Nothing here was run on a production server.

Sources: [fstab and systemd mounts](https://man7.org/linux/man-pages/man5/systemd.mount.5.html),
[dracut start options](https://man7.org/linux/man-pages/man7/dracut.cmdline.7.html),
[xfs_repair](https://man7.org/linux/man-pages/man8/xfs_repair.8.html),
[vgchange](https://man7.org/linux/man-pages/man8/vgchange.8.html),
[sshd settings](https://man7.org/linux/man-pages/man5/sshd_config.5.html),
[systemd services](https://man7.org/linux/man-pages/man5/systemd.service.5.html)

---

## See also

- [Linux — Common Issues](common-issues/index.md)
- [Linux — Diagnostics](diagnostics/index.md)
- [Linux — Escalation](escalation/index.md)
