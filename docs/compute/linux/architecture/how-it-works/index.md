---
tags:
  - architecture
  - linux
description: "How Linux works: what happens at start, services, the way to a disk, the way of a network packet, and what the memory numbers mean."
---
# Linux — How It Works

<div class="kb-summary">
How Linux works: what happens at start, services, the way to a disk, the way of a network packet, and what the memory numbers mean.

*Applies to: RHEL and Rocky 8, 9 and 10 · Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

The **kernel** is the heart of Linux. Programs never touch a disk or a network card. They ask the kernel:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "Programs and services"
k: "Kernel: checks the rights,\nshares out CPU and memory"
s: "Disks" {shape: cylinder}
n: "Network"
p -> k: "ask"
k -> s
k -> n
```

## What Happens at Start

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
f: "UEFI or BIOS"
g: "GRUB: choose a kernel"
i: "Kernel and initramfs:\nfind the main disk"
s: "systemd: mount disks,\nstart services"
l: "Ready to sign in"
f -> g
g -> i
i -> s
s -> l
```

| It stops at | Likely cause |
|---|---|
| GRUB | Boot disk or boot files are damaged |
| `dracut` or `initramfs` prompt | The main disk isn't found. Often a driver, LVM or multipath |
| *Emergency mode* | **Most often a wrong line in `/etc/fstab`** |
| A long wait, then it goes on | A service or network disk doesn't answer |

**An update broke the start?** Choose the older kernel in the GRUB menu. Linux keeps at least one old one.

Before you restart, check `/etc/fstab`:

```bash
sudo findmnt --verify
```

## Services

`systemd` starts services and watches them. These commands only read:

```bash
systemctl --failed
systemctl status <service>
journalctl -u <service> -n 50 --no-pager
```

`start` works now, `enable` works after a restart. **You normally need both:** `systemctl enable --now <service>`.

## The Way to a Disk

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Program"
c: "Page cache in memory"
f: "File system: XFS or ext4"
l: "LVM: joins and splits disks"
m: "Multipath: several\nways to one SAN disk"
d: "Disk or LUN" {shape: cylinder}
a -> c
c -> f
f -> l
l -> m
m -> d
```

LVM and multipath are only there if you set them up.

- **A write is first only in memory.** The kernel writes it to disk some seconds later. Databases ask for it at once (`fsync`). So pulling the plug can lose data.
- **XFS can't be made smaller**, ext4 can, but only when it isn't mounted. So start small, and grow.
- **The disk is full, but you can't find the files?** A deleted file keeps its space while a program has it open. See it with `lsof +L1`, and restart that program.
- **There's space, but "No space left on device"?** Then the *inodes* may be used up. Check `df -i`.

To look at it:

```bash
lsblk -f
df -hT
```

To grow a disk, follow [the procedures](../../operations/procedures/index.md).

## The Way of a Network Packet

1. The network card gives it to the kernel. With a *bond*, two cards work as one.
2. The firewall (`nftables`, set up by `firewalld` or `ufw`) lets it in or drops it.
3. The kernel gives it to the program that listens on that port.

So if a connection fails, check in this order:

```bash
ip -br addr        # is the address there?
ip route           # is there a way back?
ss -tlnp           # does the program listen? 127.0.0.1 means: only for this server
```

Then the firewall. Run as root, `ss` also shows the names of the programs.

## Memory: What the Numbers Mean

```bash
free -h
```

- Look at **available**, not at *free*. Linux uses spare memory for the page cache, and gives it back when it's needed.
- Some used swap is fine. **All the time reading and writing swap isn't.** See `si` and `so` in `vmstat 1 5`.
- If memory runs out, the kernel ends a program (*OOM killer*). Find it with `journalctl -k | grep -i 'out of memory'`.

**Load average** counts programs that want the CPU **and** programs that wait for a disk. So a high load with an idle CPU means slow storage.

## Rights

1. **Owner, group and mode** of the file.
2. **SELinux** (RHEL, Rocky) or **AppArmor** (Ubuntu) check again. They can say no, even to root.

**"Permission denied", but the rights look right?** Then look there:

```bash
sudo ausearch -m avc -ts recent        # RHEL, Rocky
sudo journalctl -k | grep -i apparmor  # Ubuntu
```

Don't switch it off. [Fix the cause](../../security/access-control/index.md) instead.

Sources: Red Hat's guides for [file systems](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/managing_file_systems/index), [LVM](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_and_managing_logical_volumes/index) and [SELinux](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/using_selinux/index), and the manual pages.

## See also

- [Design Standards](../design-standards/index.md)
- [Deploy](../../deploy/index.md)
- [Procedures](../../operations/procedures/index.md)
- [Diagnostics](../../troubleshooting/diagnostics/index.md)
