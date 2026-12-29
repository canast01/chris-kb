---
tags:
  - linux
  - troubleshooting
search:
  boost: 1.5
description: "Fix common Linux problems: failed SSH logins, network faults, full disks, services that do not start, slow disks and sudden restarts."
---
# Linux — Common Issues

<div class="kb-summary">
Find the problem, check the cause, then make the smallest fix.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
a: "What changed?"
b: "Read the logs"
q: "Is the cause clear?" {shape: diamond}
c: "Make one small fix"
d: "Collect data and escalate"
a -> b -> q
q -> c: "Yes"
q -> d: "No"
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle_brackets>` with your own value

## Start Here

```bash
uptime
systemctl --failed
df -hT
free -h
journalctl -b -p err --no-pager | tail -30
```

What changed last?

```bash
dnf history | head                 # RHEL and Rocky
tail -30 /var/log/apt/history.log  # Ubuntu
last -n 10
```

## I Can't Log In with SSH

| The message | Likely cause | Check |
|---|---|---|
| `Connection timed out` | The network, a firewall, or the server is down | `ping`, then the console |
| `Connection refused` | SSH doesn't run, or uses another port | `systemctl status sshd` and `ss -tlnp`, on the console |
| `Permission denied (publickey)` | Wrong key or user, or wrong permissions | The steps below |
| `Host key verification failed` | The server was rebuilt, **or someone is in between** | Ask the owner before you remove the old key |

For `Permission denied`, look from your side with `ssh -v`, and then on the server:

```bash
journalctl -t sshd -t sshd-session -n 30 --no-pager
namei -l /home/<user>/.ssh/authorized_keys
faillock --user <user>
chage -l <user>
```

- Only the user may write to the home folder, `.ssh` and `authorized_keys`
- `AllowGroups` may leave the user out: `sshd -T | grep -i allow`
- A directory account? See [Login doesn't work](../../directory-integration/index.md#login-doesnt-work)

## The Network Doesn't Work

Go from near to far. Stop at the first step that fails:

1. Is the link up, with the right address?

    ```bash
    ip -br link
    ip -br address
    ```

2. Can it reach the gateway?

    ```bash
    ip route
    ping -c 3 <gateway>
    ```

3. Does the name work?

    ```bash
    getent hosts <server_name>
    ```

4. Is the port open?

    ```bash
    curl -v --connect-timeout 5 telnet://<server>:<port>
    ```

    `Connected` is good. `refused` means that the server answers, but nothing listens. No answer often means a firewall. Press Ctrl+C to stop.

5. Do the packets come back?

    ```bash
    tcpdump -ni any host <server> and port <port> -c 20
    ```

Ping can be blocked while everything else works, so don't stop at step 2 only because of that.

## The Disk Is Full

See [Disk space cleanup](../../operations/runbooks/disk-space-cleanup.md).

Still "No space left", but `df -h` looks fine? Check `df -i`: there may be too many small files.

## A Service Doesn't Start

See [Service restart](../../operations/runbooks/service-restart.md).

## "Permission Denied", but the Permissions Are Right

Look at every folder on the way with `namei -l <full_path>`. Then check SELinux or AppArmor. See [Fix an SELinux denial](../../security/access-control/index.md#fix-an-selinux-denial).

## The Server Is Slow

```bash
vmstat 1 5
```

| Column | High means | Go to |
|---|---|---|
| `us`, `sy` | The processor is busy | [High CPU](../high-cpu/index.md) |
| `wa`, `b` | Programs wait for a disk | Slow disks, below |
| `si`, `so` | Memory is short, and Linux is swapping | Out of memory, below |
| `st` | The virtualization host is too busy | The team that runs the host |

Ignore the first line. It's the average since the last start.

### Slow disks

```bash
iostat -xz 1 5
pidstat -d 1 5
```

`r_await` and `w_await` show how long each request takes, in milliseconds. Compare them with a normal day. `%util` near 100% doesn't always mean full on SSDs and storage arrays, because they do many things at once.

### Out of memory

```bash
journalctl -k -b | grep -iE "out of memory|oom-kill"
ps aux --sort=-%mem | head
```

Linux stops a large program when memory runs out. The one it stopped **isn't always the one that caused it**.

## A File System Became Read-Only

Linux does this to protect the data after an error.

```bash
journalctl -k -b | grep -iE "I/O error|xfs|ext4|remount"
```

1. Check that you have a good backup.
2. Check the disk, the paths or the storage. A repair doesn't help on a broken disk.
3. Plan downtime. **Unmount it before any repair.** Look first, without changing anything: `xfs_repair -n <device>` for XFS, or `e2fsck -n <device>` for ext4.

Never use `xfs_repair -L` unless support tells you to: it throws away the latest changes.

## The Server Restarted by Itself

```bash
last -x -n 10 reboot shutdown
journalctl --list-boots
journalctl -b -1 -n 50 --no-pager
ls -l /var/crash
```

- A normal shutdown shows systemd stopping services at the end of the log
- If the log just **stops**, think of power, hardware, the virtualization host, or a kernel crash
- Files in `/var/crash` come from a kernel crash. Keep them for support

## Verify

- The problem is gone for the person who reported it
- `systemctl --failed` is empty
- It still works after 15 minutes
- You wrote down the cause, and not only the fix

## See also

- [Diagnostics](../diagnostics/index.md)
- [Escalation](../escalation/index.md)
- [Known issues](../../operations/common-issues/index.md)
