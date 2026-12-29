---
tags:
  - linux
  - troubleshooting
search:
  boost: 1.5
description: "Collect facts about a Linux problem: logs, kernel messages, SELinux, performance history and an sos report for support."
---
# Linux — Diagnostics

<div class="kb-summary">
Where to look, which command to use, and how to collect data for support.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
q: "What is wrong?" {shape: diamond}
a: "Service log"
b: "Kernel log"
c: "Security log"
d: "Performance tools"
q -> a: "A service"
q -> b: "Hardware or disk"
q -> c: "Access denied"
q -> d: "Slow"
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** these commands only read, but some slow the server down. The page says which ones
- **Names:** replace anything in `<angle_brackets>` with your own value

First write down the exact message, the time it started, and who sees it.

## Logs

```bash
journalctl -u <service> --since "<start_time>" --until "<end_time>"
journalctl -b -p err
journalctl -b -1 -p err
```

`-b -1` is the start before this one. If it finds nothing, the log may not be kept on disk:

```bash
journalctl --list-boots
ls -d /var/log/journal
```

To keep it, make that folder and restart the log service:

```bash
mkdir -p /var/log/journal
systemctl restart systemd-journald
journalctl --flush
```

Other places to look:

| What | RHEL and Rocky | Ubuntu |
|---|---|---|
| Logins | `/var/log/secure` | `/var/log/auth.log` |
| General | `/var/log/messages` | `/var/log/syslog` |
| Package changes | `dnf history` | `/var/log/apt/history.log` |
| Security | `/var/log/audit/audit.log` | `journalctl -k`, for AppArmor |
| Kernel crashes | `/var/crash` | `/var/crash` |

## Kernel and Hardware

```bash
dmesg -T --level=err,warn | tail -50
smartctl -H /dev/<disk>
```

The times in `dmesg -T` can be wrong after a virtual machine was paused. Use `journalctl -k` for the right ones.

`smartctl` works on local disks. On a virtual machine or a storage array, check the host or the array.

## Access Denied

```bash
ausearch -m AVC,USER_AVC -ts recent -i     # RHEL and Rocky
journalctl -k | grep 'apparmor="DENIED"'   # Ubuntu
```

Then see [Access control](../../security/access-control/index.md).

## Performance

| Question | Command |
|---|---|
| Processor, memory or disk? | `vmstat 1 5` |
| Which program? | `pidstat 1 5`. Add `-d` for disks or `-r` for memory |
| How slow are the disks? | `iostat -xz 1 5` |
| Network errors? | `ip -s link` |
| Lost packets? | `nstat -az TcpRetransSegs` |

**What happened last night?** The `sysstat` package keeps history. Turn it on **before** you need it:

```bash
systemctl enable --now sysstat
sar -u
sar -d
```

For an older day, add the file: `/var/log/sa/sa<day>` on RHEL and Rocky, or `/var/log/sysstat/sa<day>` on Ubuntu, with `sar -u -f <file>`.

## Look Inside a Program

```bash
ls /proc/<process_id>/fd | wc -l
grep -E "open files|processes" /proc/<process_id>/limits
lsof -p <process_id>
```

If the first number is close to the limit for open files, that's your problem.

Programs in state `D` wait for a disk or a network share, and even `kill -9` can't stop them:

```bash
ps -eo pid,stat,wchan:30,cmd | awk '$2 ~ /^D/'
```

!!! warning "strace slows the program down a lot"
    Use it for a few seconds, and ask first in production: `strace -f -p <process_id> -o /tmp/trace.txt`. The file can hold passwords and customer data.

## Collect Data for Support

`sos` gathers settings and logs in one file:

```bash
dnf install sos          # Ubuntu: apt install sosreport
sos report --batch
```

It can take several minutes. The file is in `/var/tmp` on RHEL, and in `/tmp` on Ubuntu.

It can hold secrets. `sos report --clean` hides host names, addresses and user names, but **not everything**. Check it before you send it. See [Escalation](../escalation/index.md).

## Verify

- You can name the cause, and show the line or number that proves it
- After the fix, the same command shows that it's gone

## See also

- [Common issues](../common-issues/index.md)
- [High CPU](../high-cpu/index.md)
- [Escalation](../escalation/index.md)
