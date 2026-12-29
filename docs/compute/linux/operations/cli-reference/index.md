---
tags:
  - linux
  - operations
description: "Everyday Linux commands for RHEL, Rocky and Ubuntu, grouped by task, with a clear mark on commands that change something."
---
# Linux — CLI Reference

<div class="kb-summary">
The everyday Linux commands, and which ones change something.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: right
a: "Look first"
b: "Agree on the change"
c: "Change one thing"
d: "Check again"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** the first part of this page only reads. The second part changes things, so get approval first
- **Names:** replace anything in `<angle_brackets>` with your own value

## Commands That Only Read

### The system

```bash
cat /etc/os-release
uname -r
uptime
hostnamectl
timedatectl
```

### Processor and memory

```bash
nproc
top -b -n1 | head -20
ps aux --sort=-%cpu | head
ps aux --sort=-%mem | head
free -h
vmstat 1 5
```

In `free`, look at **available**, not **free**. Linux uses spare memory to speed up the disks, and gives it back when needed.

### Disks

```bash
df -hT
df -i
lsblk -f
findmnt
pvs; vgs; lvs
iostat -xz 1 5
```

`iostat` is in the `sysstat` package.

### Network

```bash
ip -br address
ip route
ss -tulpn
ip -s link
nmcli device status      # RHEL and Rocky
netplan status           # Ubuntu 24.04 and later
resolvectl status        # Ubuntu
```

### Services and logs

```bash
systemctl --failed
systemctl status <service>
systemctl list-unit-files --type=service --state=enabled
journalctl -u <service> --since "1 hour ago"
journalctl -b -1 -p err
journalctl -k
```

`-b -1` shows the start before this one. It only works if the log is kept on disk.

### Packages

| Task | RHEL and Rocky | Ubuntu |
|---|---|---|
| See updates | `dnf check-update` | `apt list --upgradable` |
| Is it installed? | `rpm -q <package>` | `dpkg -l <package>` |
| Which package owns a file? | `rpm -qf <file>` | `dpkg -S <file>` |
| See past changes | `dnf history` | `/var/log/apt/history.log` |

`apt list` uses the last list it downloaded. Run `apt update` first to refresh it.

### Users and access

```bash
id <user>
getent passwd <user>
last -n 20
sudo -l -U <user>
```

### Firewall

```bash
firewall-cmd --get-active-zones    # RHEL and Rocky
firewall-cmd --list-all            # RHEL and Rocky
ufw status verbose                 # Ubuntu
```

## Commands That Change Something

| Command | What to know |
|---|---|
| `systemctl restart <service>` | Users may lose their connection. `reload` is gentler, if the service supports it |
| `kill <process_id>` | Asks the program to stop. Use `kill -9` only if that fails: it can't save its work |
| `lvextend -r -L +<size>G <volume>` | Grows the volume **and** the file system. XFS can't be made smaller again |
| `chronyc makestep` | The clock jumps. That can upset databases and clusters |
| `systemctl mask <service>` | Nothing can start the service, until you `unmask` it |
| `journalctl --vacuum-time=7d` | Deletes older logs for good |

To add users, change the network or grow a disk, follow the [procedures](../procedures/index.md).

## Verify

After any change, look again with the command you used before it. Then check the application itself.

## See also

- [Procedures](../procedures/index.md)
- [Health checks](../health-checks/index.md)
- [Scripts](../scripts/index.md)
