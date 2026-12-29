---
tags:
  - linux
  - operations
description: "Find what fills a Linux disk, free space safely, and stop it from filling again, without deleting files that are still needed."
---
# Disk Space Cleanup Runbook

<div class="kb-summary">
Find what fills the disk, and free space without deleting something you need.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
a: "Which file system is full?"
b: "What is using the space?"
q: "Safe to remove?" {shape: diamond}
c: "Clean it up"
d: "Ask the owner,\nor grow the disk"
a -> b -> q
q -> c: "Yes"
q -> d: "Not sure"
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** cleaning up deletes data for good. Ask the owner about anything you don't recognize
- **Names:** replace anything in `<angle_brackets>` with your own value

## 1. Find the Full File System

```bash
df -hT
df -i
```

If `df -i` shows 100%, there's space left but no room for more **files**. Look for a folder with a huge number of small files.

## 2. Find What Uses the Space

`-x` stays on one file system:

```bash
du -xh --max-depth=1 <folder> | sort -h | tail
find <folder> -xdev -type f -size +500M -exec ls -lh {} +
```

Go deeper into the largest folder each time.

### Find deleted files that still use space

If `df` shows much more than `du`, a program may hold a deleted file open:

```bash
lsof +L1
```

The space comes back when that program restarts. See [Service restart](service-restart.md).

## 3. Free Space

Start at the top. These are the safest first:

| What | RHEL and Rocky | Ubuntu |
|---|---|---|
| Downloaded packages | `dnf clean packages` | `apt clean` |
| Old kernels | `dnf remove --oldinstallonly` | `apt autoremove --purge` |
| Old system logs | `journalctl --vacuum-size=500M` | The same |

Read the list before you say yes. The kernel in use must stay, and keep one older kernel as a way back. On Ubuntu, check that `apt autoremove` doesn't remove something you need.

Old system logs are gone for good. If you need them for an audit or an open problem, copy them first.

### A log file that keeps growing

Don't delete it: the program keeps writing to the deleted file. Copy it if you need it, then empty it:

```bash
cp -p <log_file> <other_disk>/
truncate -s 0 <log_file>
```

Then find out why it grows, and set up `logrotate` for it.

### Leave these alone

- **Database files**, such as those in `/var/lib/mysql` and `/var/lib/pgsql`. That includes their logs: deleting them can destroy the database
- **`/var/crash`**, if there's an open support case
- **`/tmp`** by hand. Linux cleans it by itself, usually after 10 days, and running programs may use files there

## 4. Still Not Enough?

[Grow the file system](../procedures/index.md#grow-a-file-system). It can stay in use.

## Verify

```bash
df -hT <folder>
systemctl --failed
```

- The file system is under 80%
- The application still works. Some need a restart after a full disk
- You know why it filled up, and wrote it down

## See also

- [Scripts](../scripts/index.md#check-disk-space) warn you earlier
- [Server reboot](server-reboot.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
