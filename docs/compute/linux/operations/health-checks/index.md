---
tags:
  - linux
  - operations
description: "A short health check for one Linux server: failed services, disk, memory, processor, time and logs, with limits and what to do next."
---
# Linux — Health Checks

<div class="kb-summary">
A short check of one server, what good looks like, and where to go if a check fails.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
a: "Run the routine"
q: "Anything outside the limits?" {shape: diamond}
b: "Compare with a normal day"
c: "Note it and finish"
d: "Open Common issues"
a -> q
q -> b: "Yes"
q -> c: "No"
b -> d: "Still wrong"
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`. Without it, some checks show less
- **Changes:** none. Every command on this page only reads
- **Names:** replace anything in `<angle_brackets>` with your own value

## Run This Routine

```bash
# Which system, and how long has it been up?
grep PRETTY_NAME /etc/os-release; uname -r; uptime

# Services that failed
systemctl --failed

# Space, and the number of files
df -hT -x tmpfs -x devtmpfs
df -i -x tmpfs -x devtmpfs

# Memory, and work waiting for the processor
free -h
nproc; cat /proc/loadavg

# Is the clock right?
timedatectl

# Errors since the last start
journalctl -b -p err --no-pager | tail -30

# Did Linux stop a program because memory ran out?
journalctl -k -b | grep -iE "out of memory|oom-kill"
```

Then check for updates and a waiting restart.

RHEL and Rocky:

```bash
dnf check-update --security
dnf needs-restarting -r
```

Ubuntu:

```bash
apt list --upgradable
ls /run/reboot-required
```

"No such file" is the good answer on Ubuntu: no restart is waiting.

## What Good Looks Like

These limits are starting points. Set your own from what's normal for each server.

| Check | Good | Look closer |
|---|---|---|
| Failed services | None | Any |
| Disk space | Under 80% | Over 80%. Act at 90% |
| Number of files (`df -i`) | Under 80% | Over 80% |
| Memory **available** | Over 20% | Under 10% |
| Load, 15 minutes | Lower than the number of processors | Higher for a long time |
| Clock | `System clock synchronized: yes` | `no` |
| Out of memory | No lines | Any line |
| Waiting restart | No | Yes, for more than a few days |

Two of these are easy to misread:

- **Load isn't only the processor.** Linux also counts programs that wait for a disk. High load with a quiet processor often means slow storage.
- **Full memory isn't a problem by itself.** Look at *available*, not *free*.

## If a Check Fails

| What failed | Go to |
|---|---|
| Disk space | [Disk space cleanup](../runbooks/disk-space-cleanup.md) |
| A service | [Service restart](../runbooks/service-restart.md) |
| Load or processor | [High CPU](../../troubleshooting/high-cpu/index.md) |
| A waiting restart | [Server reboot](../runbooks/server-reboot.md) |
| Clock | [Set the time servers](../procedures/index.md#set-the-time-servers) |
| Anything else | [Common issues](../../troubleshooting/common-issues/index.md) |

## Verify

Save the results with the date. Next time, compare: a slow change often shows a problem before a limit does.

## See also

- [Scripts](../scripts/index.md) check many servers
- [Common issues](../../troubleshooting/common-issues/index.md)
- [Hardening](../../security/hardening/index.md)
