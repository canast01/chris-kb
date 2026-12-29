---
tags:
  - linux
  - faq
  - operations
description: "Short answers about Linux versions, updates, restarts, disks, SSH, SELinux, load and backups."
---
# Linux — Frequently Asked Questions

<div class="kb-summary">
Short answers to common questions about running Linux servers.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: right
a: "Supported version"
b: "Regular updates"
c: "Tested backups"
a -> b -> c
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## General

**Q: Which version does this server run?**
A: `cat /etc/os-release` shows the system, and `uname -r` shows the kernel.

**Q: How long is my version supported?**
A: RHEL 9 gets fixes until May 2032, and Ubuntu 24.04 until May 2029. The full list is in [Known issues](common-issues/index.md#support-dates).

**Q: Is CentOS still safe to use?**
A: CentOS Linux gets no more updates. Move to RHEL, Rocky or AlmaLinux. CentOS Stream still exists, but it gets changes **before** RHEL does.

## Configuration

**Q: Why is my SSH setting ignored?**
A: SSH uses the first value it finds, and another file probably comes first. Run `sshd -T` to see what it uses. See [Known issues](common-issues/index.md#an-ssh-setting-is-ignored).

**Q: Can I turn SELinux off if an application doesn't work?**
A: No. Find what it blocks, and allow only that. See [Access control](../security/access-control/index.md#fix-an-selinux-denial).

**Q: Should I drop the disk cache to free memory?**
A: No. Linux gives that memory back when a program needs it. Dropping it only makes the server slower for a while.

## Operations

**Q: Do I have to restart after every update?**
A: Only after some, such as the kernel or glibc. Check with `dnf needs-restarting -r`, or look for `/run/reboot-required` on Ubuntu.

**Q: Can I fix the kernel without a restart?**
A: Partly. RHEL has `kpatch`, and Ubuntu has Livepatch. They fix some serious problems until your next planned restart, but don't replace it.

**Q: Can I undo an update?**
A: Not safely for system packages. Take a snapshot or a backup first. See [Go back](install-upgrade/index.md#go-back).

**Q: How do I make a disk larger?**
A: Use `lvextend -r`, while it stays in use. See [Grow a file system](procedures/index.md#grow-a-file-system).

## Troubleshooting

**Q: The load is high, but the processor is quiet. Why?**
A: Linux also counts programs that wait for a disk. Look for slow storage or a network share that's gone. See [High CPU](../troubleshooting/high-cpu/index.md).

**Q: The disk is full, but I can't find the files. Why?**
A: A program may still hold a deleted file open. See [Disk space cleanup](runbooks/disk-space-cleanup.md#find-deleted-files-that-still-use-space).

**Q: The log shows file system errors. What now?**
A: Check that the backup is good, then plan downtime. **Never repair a file system while it's in use.** For XFS, use `xfs_repair -n` to look first. For ext4, use `e2fsck -n`.

## Backup and Recovery

**Q: What should I back up?**
A: The data, `/etc`, and the list of packages. Back up databases with their own tools. See [Backup and restore](backup-restore/index.md).

**Q: Is a snapshot a backup?**
A: No. It usually sits on the same storage, so one failure can take both. Use it for a day or two around a change.

## See also

- [Procedures](procedures/index.md)
- [Common issues](../troubleshooting/common-issues/index.md)
- [Health checks](health-checks/index.md)
