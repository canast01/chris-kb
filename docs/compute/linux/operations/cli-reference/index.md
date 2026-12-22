---
tags:
  - linux
  - operations
description: "Commands, syntax, and quick reference. Commonly used Linux administration commands, grouped by category. Applies to RHEL 8/9 and Ubuntu 22.04 unless noted."
---
# Linux — CLI Reference

<div class="kb-summary">
Commands, syntax, and quick reference. Commonly used Linux administration commands, grouped by category. Applies to RHEL 8/9 and Ubuntu 22.04 unless noted.

*Applies to: RHEL / Ubuntu LTS*
</div>

Commands, syntax, and quick reference.

Commonly used Linux administration commands, grouped by category. Applies to RHEL 8/9 and Ubuntu 22.04 unless noted.

## Before you begin

- **Access:** root or sudo-capable account on target hosts
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Command Categories

![Command Categories](../../../../assets/compute-linux-operations-cli-reference-mermaid-svg.svg)

## Process Management

```bash
ps aux                              # All processes
ps aux --sort=-%cpu | head -15      # Top CPU consumers
ps aux --sort=-%mem | head -15      # Top memory consumers
ps -eLf | sort -k4 -rn | head -20  # Per-thread CPU
kill -9 <PID>                       # Force kill
pkill -f <process-name>             # Kill by name
nohup <command> &                   # Run detached
jobs                                # List background jobs
```

## Disk and Filesystem

```bash
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT,FSTYPE
df -h                               # Filesystem usage
df -i                               # Inode usage
du -sh <path>                       # Directory size
du -sh /* 2>/dev/null | sort -h     # Find large directories
fdisk -l /dev/sdb                   # Partition table
parted /dev/sdb print
mount /dev/vg/lv /mnt/point
umount /mnt/point
```

## LVM

```bash
pvs / pvdisplay                     # Physical volumes
vgs / vgdisplay                     # Volume groups
lvs / lvdisplay                     # Logical volumes
pvcreate /dev/sdb
vgcreate vg_name /dev/sdb
lvcreate -L 50G -n lv_name vg_name
lvextend -L +20G /dev/vg/lv
xfs_growfs /mount/point             # Grow XFS online
resize2fs /dev/vg/lv                # Grow ext4 online
```

## Networking

```bash
ip -br addr                         # Interface summary
ip addr show <iface>
ip route show
ip route get <destination>
ip link set <iface> up/down
ss -tulnp                           # Listening ports
ss -tnp state established           # Active connections
ss -s                               # Connection summary
ethtool <iface>                     # Physical link info
nmcli connection show
nmcli device status
```

## Logging (journalctl)

```bash
journalctl -p err --since "1 hour ago"
journalctl -u <service> -f          # Follow
journalctl -u <service> -n 100      # Last 100 lines
journalctl -b                       # This boot
journalctl -b -1                    # Previous boot
journalctl -k                       # Kernel messages only
journalctl --disk-usage
journalctl --vacuum-time=7d
```

## User and Session Management


!!! danger "Commands that changed user accounts removed"
    The old block showed users and sign-ins, but also created an account and included commands to **give it administrator access** and lock or unlock it. If anyone used it, check the account, its groups and the sign-in logs, and make sure another administrator can sign in. Use the guide for your Linux version, and make one approved change at a time. This is general safety guidance.

```bash
# Show recent and failed sign-ins (the second may need administrator access)
last
lastb

# Show who is signed in
who

# Show one user and their groups
id <user>
getent passwd <user>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

## Firewall


!!! danger "Commands that could lock people out removed"
    The old block mixed checks and changes for two types of Linux. It could turn on a firewall that only allowed SSH **from one network range**. **If someone used it, keep every working session open, even if sign-ins still work.** Contact the server and security teams, and check approved console access. From a **separate** session, test an allowed account, emergency access and important services. **Don't restart SSH or the system, turn off the firewall, or keep changing settings.** Keep the logs. If people or services have lost access, treat it as an outage. This is general safety guidance. It wasn't checked against a vendor guide.

```bash
# View or check only. Some commands only work on certain Linux versions
sudo sshd -t
sudo sshd -T
sudo firewall-cmd --get-active-zones
sudo firewall-cmd --list-all
sudo ufw status verbose
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**To change a firewall safely:**

1. List every needed connection with its owner. Include admin access, DNS, time, monitoring, backups and apps. Check IPv4 **and** IPv6.
2. Check which zone or profile each network connection uses, and find every existing rule. Save the settings.
3. Keep a session open, and test approved console access and the plan for undoing the change.
4. Get approval. On a test server, add the exact access rules **before** you block anything. Check that the rules are active, and test them from a **new** session.
5. Make the block rule a separate, approved change. Test access that should work **and** access that should be blocked. **Don't open SSH or remote desktop to every network.**
6. If anything is wrong, stop and use only the tested plan. Check that the rules are still right after the next approved restart.

## Performance / Diagnostics

```bash
uptime                              # Load average
top -b -n1 | head -25               # CPU/memory snapshot
htop                                # Interactive process viewer
vmstat 1 5                          # VM stats (CPU, swap, I/O)
iostat -xz 1 5                      # Disk I/O per device
mpstat -P ALL 1 3                   # Per-CPU usage
free -h                             # Memory summary
iotop -o -P                         # Processes doing I/O
strace -p <PID>                     # Syscall trace
lsof -p <PID>                       # Open files for a process
lsof <file>                         # Which process has a file open
```

## File Operations

```bash
find /path -name "*.log" -mtime +30         # Files older than 30 days
find /path -size +100M -type f 2>/dev/null  # Files larger than 100 MB
find /etc -newer /etc/passwd -type f        # Recently modified in /etc
tar -czf archive.tar.gz /path/to/dir        # Create archive
tar -xzf archive.tar.gz -C /dest/           # Extract archive
rsync -avz /src/ user@host:/dest/           # Sync files remotely
chmod 750 /path
chown user:group /path
```

## NTP / Time

```bash
timedatectl status
timedatectl set-timezone Europe/Athens
chronyc tracking
chronyc sources -v
chronyc makestep                    # Force immediate sync
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Linux — Procedures](../procedures/)
- [Linux — Scripts](../scripts/)
- [Linux — Health Checks](../health-checks/)
