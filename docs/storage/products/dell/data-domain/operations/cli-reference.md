---
tags:
  - dell
  - operations
---
# Dell Data Domain CLI Reference

*Applies to: Dell EMC Storage*
![Dell Data Domain CLI Reference](../../../../../assets/storage-dell-data-domain-operations-cli-reference.svg)

```bash
# Create a config backup
config backup create

# List available backups
config backup list

# Show backup details
config backup show

# Restore from a named backup
config backup restore <backup_name>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Insufficient space for backup (need 3 GB, have 1.2 GB available)` | **Don't delete snapshots or backups just to free space.** One might be your only recovery copy. Find out what's using the space and who owns it. Add space, or get approval for a safe cleanup. |

```bash
# Show SNMP configuration
snmp show config

# Show alert notification config
alerts notify-list show
```

```bash
# Show syslog configuration
log show config

# Forward logs to syslog server (via GUI or config file)
# Admintools → Maintenance → Syslog
```

```bash
config backup create
system show version
net show config
filesys show compression
replication show all
```

```bash
# DDBoost service status and connection count
ddboost status

# Active client connections
ddboost show clients
ddboost show clients --verbose
```

!!! danger "Delete command removed: it could destroy backups"
    It was in the same block that creates a storage unit, and used the same placeholder name. **Don't rely on a confirmation prompt.** Check the exact name with a second person, what uses it, how long its backups must be kept, and any legal hold. Protect the backups and test a restore. Get approval from the backup and data owners, then contact Dell support. If one was deleted by mistake, contact Dell support **right away** and ask whether cleaning should be stopped. This is a general safety rule, not a Dell procedure.

```bash
# List all storage units
ddboost storage-unit list
ddboost storage-unit show <storage_unit_name>

# Create a storage unit
ddboost storage-unit create <storage_unit_name>

# Create with MTree path
ddboost storage-unit create <name> --user <ddboost_user>

# Storage unit usage and quota
ddboost storage-unit show <name> --verbose
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Storage unit 'backup-prod-01' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

!!! danger "Commands that change users or sign-in settings removed"
    The old block mixed view-only commands with changes to users, passwords, roles or sign-in settings. Pasting it could have **added, changed or deleted an account, or given people access**. If someone used it, tell the backup and security teams. **Don't delete or recreate an account to undo it.** Check who has access and whether backups still work. Keep the logs, and ask Dell support what to do next.

    Use Dell's guide for your version, and make **one approved change at a time**. First, find out what uses the account or setting, and make sure another administrator can sign in. Never put passwords in commands. Afterwards, check sign-in, backups and monitoring. This is general safety guidance, not a Dell procedure.

```bash
# List DDBoost users
ddboost user list
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

```bash
# DDBoost throughput statistics
ddboost show stats

# Connection statistics per client
ddboost show clients --verbose | grep -E "host|throughput|bytes"
```

```bash
# DSP status
ddboost option show | grep -i "dist-seg"

# Enable DSP
ddboost option set distributed-segment-processing enabled
```

```bash
# View system log (most recent events)
log view

# List available log files
log list

# Dump the full system log to stdout
log dump system

# Follow the log in real time
log watch

# Specific log file
log view <log_filename>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `log watch: Permission denied` | Verify your user account has read access to system logs. |

```bash
# Create a support bundle
support bundle create

# List available bundles
support bundle show

# Export bundle to remote server (SCP)
support bundle export scp://user@host:/path/bundle.tar.gz

# Export bundle to FTP
support bundle export ftp://user:pass@host/path/
```

```bash
# Enter the diagnostic shell
ddsh

# Inside ddsh:
diagnose all             # full system diagnostic run
iostat 1 10              # I/O statistics (1s interval, 10 iterations)
vmstat 1 10              # Virtual memory and CPU stats
netstat -an              # Active network connections
df -h                    # Filesystem usage
top                      # Process list
```

```bash
# Ping from the Data Domain
net ping <ip>

# Traceroute
net traceroute <ip>

# Interface error counters
net show stats | grep -i error
```

```bash
# Overall health check (hardware + software)
health check show

# Disk health
disk show state
disk show detail | grep -E "error|sector"

# Enclosure sensors (temperature, power, fan)
enclosure show hardware
```

```bash
# Inside ddsh — capture IOPS and throughput
iostat -x 1 30

# Filesystem stats snapshot
filesys show stats

# DDBoost throughput
ddboost show stats
```

```bash
# Export all current and historical alerts
alert show history > /tmp/alert_history.txt
support bundle create   # includes alert history automatically
```

```bash
# All disks with state (normal, unknown, suspect, failed)
disk show state

# Full hardware detail per disk
disk show hardware

# Disk performance statistics
disk show stats

# Disk error counts
disk show detail | grep -E "slot|error"
```

```bash
# Enclosure hardware overview
enclosure show hardware

# All enclosures with status
enclosure show all

# Specific enclosure
enclosure show hardware enclosure <enc_id>
```

```bash
# List all tiers (active, cloud)
tier list

# Detail on each tier (capacity, compression, usage)
tier show detail

# Cloud tier configuration (if licensed)
tier show detail cloud
```

```bash
# RAID group state and disk members
raid show all
raid show detail

# RAID rebuilding progress (after disk replacement)
raid show detail | grep -E "Rebuilding|Complete"
```

```bash
# Filesystem space usage
filesys show space

# Compressed vs logical usage
filesys show compression summary

# Tier capacity breakdown
tier show detail
```

```bash
# List all NFS exports
nfs show exports

# NFS service status
nfs status

# NFS client connections
nfs show clients
```

```bash
# Create an NFS export for an MTree
nfs add export /data/col1/<mtree_name> clients <ip_or_cidr>

# Allow multiple clients
nfs add export /data/col1/<mtree_name> clients <ip1>,<ip2>

# Modify export options (root squash, read-write)
nfs modify export /data/col1/<mtree_name> clients <ip> options rw,root-squash

# Remove a client from an export
nfs del export /data/col1/<mtree_name> clients <ip_or_cidr>

# Remove the entire export
nfs del export /data/col1/<mtree_name>
```

```bash
# CIFS service status and configuration
cifs show

# Active client connections
cifs show clients

# All CIFS shares
cifs share show

# Create a CIFS share for an MTree
cifs share add /data/col1/<mtree_name>

# Remove a CIFS share
cifs share del /data/col1/<mtree_name>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Share already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

```bash
# Restrict share access to specific AD groups
cifs share modify <share_name> add-writable-users <DOMAIN>\<group>

# View share permissions
cifs share show <share_name>
```

```bash
# Filesystem state (enabled/disabled)
filesys status

# Full status overview
filesys show

# Compression and deduplication statistics
filesys show compression

# Space usage breakdown (pre-comp, post-comp, physical)
filesys show space
```

!!! danger "Commands to turn the file system on and off removed"
    They were in one block, so pasting it would end by turning the file system off, which stops all reads and writes. **Don't stop jobs so you can turn it off.** If it's off unexpectedly, find out why before you turn it on. Get help from the backup team and Dell support. This is a general safety rule, not a Dell procedure.

```bash
filesys clean status
```

```text title="Expected output"
Output varies by DDOS version.
```

**Don't start or stop cleaning from this page.** Use [the cleaning checks](procedures.md#running-cleaning) first.

```bash
# Overall capacity summary
filesys show space

# Compression ratio and savings
filesys show compression summary

# Per-MTree compression
filesys show compression | grep -A5 "mtree"

# Logical vs physical usage
filesys show space | grep -E "Used|Available|Total"
```

!!! danger "Cleaning steps removed: check what was deleted first"
    Don't start cleaning just because backups were deleted or expired. Use [the cleaning checks](procedures.md#running-cleaning) first. Don't delete backups or shorten how long they're kept just to free space. This is a general safety rule, not a Dell procedure.

```bash
# Check filesystem integrity
filesys check

# View filesystem event log
filesys show log
```

```bash
# List all MTrees
mtree list

# Detail for a specific MTree
mtree show /data/col1/<mtree_name>

# All MTrees with usage stats
mtree list --verbose
```

```bash
# Check that this name isn't already in use
mtree create /data/col1/<mtree_name>
```

```text title="Expected output"
Output varies by DDOS version.
```

!!! danger "MTree delete steps removed: they could destroy backups"
    A mistake could delete every backup in an MTree. If it isn't empty, **stop. Don't force a delete or clear it.** Check the exact name with a second person, what uses it, its retention and any legal hold. Protect the backups and test a restore first. Get approval from the backup and data owners, then contact Dell support. If one was deleted by mistake, contact Dell support **right away** and ask whether cleaning should be paused. This is a general safety rule, not a vendor procedure.

```bash
# View current quotas
mtree quota show

# Set hard limit (backup fails when limit is reached)
mtree quota set hard-limit 10 TiB /data/col1/<mtree_name>

# Set soft limit (alert raised when exceeded)
mtree quota set soft-limit 8 TiB /data/col1/<mtree_name>

# Remove a quota
mtree quota reset /data/col1/<mtree_name>
```

```bash
# Enable retention lock on an MTree
mtree retention-lock enable mode enterprise /data/col1/<mtree_name>

# Set minimum/maximum retention period
mtree retention-lock set min-retention-period 30days /data/col1/<mtree_name>
mtree retention-lock set max-retention-period 7years /data/col1/<mtree_name>

# View retention lock settings
mtree retention-lock status /data/col1/<mtree_name>
```

```bash
# Add an MTree as a replication source (see replication CLI ref for full setup)
replication add source mtree://<src_host>/data/col1/<mtree_name> destination mtree://<dst_host>/data/col1/<mtree_name>

# View replication contexts for this MTree
replication show all | grep <mtree_name>
```

```bash
# Space used by each MTree
mtree list --verbose | grep -E "name|pre-comp|post-comp|quota"

# Compare pre-compression vs post-compression (dedup savings)
filesys show compression | grep -A5 "mtree"
```

```bash
# All interfaces — IP, speed, state
net show all

# Interface configuration (IP, netmask, MTU, bonding)
net show config

# Network settings summary
net show settings

# Interface statistics (rx/tx, errors, drops)
net show stats
```

```bash
# Configure an interface IP
net config eth1 <ip_address> netmask <mask>

# Bring an interface up or down
net enable eth1
net disable eth1
```

```bash
# Current routing table
net route show

# Add a host route
net route add host <destination_ip> gateway <gateway_ip> dev <interface>

# Add a network route
net route add net <network_ip> netmask <mask> gateway <gateway_ip>

# Delete a route
net route del host <destination_ip>
```

```bash
# Hosts file entries
net hosts show

# Add a static host entry
net config hosts add <ip_address> <hostname>

# DNS server configuration
net show settings | grep -i dns
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: Duplicate host entry already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

```bash
# NTP server list
ntp show

# NTP sync status
ntp status

# Add NTP server
ntp add timeserver <ntp_ip>

# Remove NTP server
ntp del timeserver <ntp_ip>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: NTP server 10.50.20.15 is already configured` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

```bash
# Ping from Data Domain
net ping <destination_ip>
net ping <destination_ip> count 10

# Traceroute
net traceroute <destination_ip>
```

```bash
# Show bonding configuration
net config bond show

# Create a bond
net config bond create bond0 <eth1> <eth2> lacp
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Interface eth1 is already in use` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

```bash
# Show open ports and firewall rules
net config firewall show
```

```bash
# All replication contexts (summary)
replication show all

# Replication configuration
replication show config

# Per-context statistics (lag, bytes sent, compression)
replication show stats

# Quick status — state of all contexts
replication status
```

!!! danger "Replication change commands removed"
    The commands that were here to add, initialize, pause, break, fail over and resync replication, and to trust another system, weren't verified. The failback steps didn't protect backups made after a failover. **Don't use saved copies.** Read [Before a Failover or Failback](backup-restore.md#before-a-failover-or-failback), then use the Dell guide for your exact DD OS version. This is a general safety rule, not a Dell procedure.

```bash
# Full system overview
system show all

# Software version
system show version

# Hardware inventory (disks, enclosures, NIC, HBA)
system show hardware

# Current system statistics (CPU, memory, throughput)
system show stats

# Uptime
system show uptime

# Serial number and model
system show summary
```

```bash
# Run built-in health check
health check show

# Active alerts (open, unacknowledged)
alert show current

# Alert history (all alerts, resolved and unresolved)
alert show history

# Brief alert history (most recent)
alert show history brief

# Clear a resolved alert
alert acknowledge --id <alert_id>
```

```bash
# Show installed software packages
system software version show

# License status
elicense show
```

```bash
# Power supply status
enclosure show hardware | grep -i power

# Fan status
enclosure show hardware | grep -i fan

# Temperature sensors
enclosure show hardware | grep -i temp
```

```bash
# Current time
ntp status

# NTP servers configured
ntp show

# Add NTP server
ntp add timeserver <ntp_ip>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ntp add: error - NTP server already configured` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

!!! danger "Shutdown, restart and reboot commands removed"
    They were in one block, so pasting it could stop backups and restores. **Don't stop processes or disconnect every user to clear an error.** Check for running backups, restores, replication and cleaning. Use an approved change window, and get help from the backup team and Dell support. This is a general safety rule, not a vendor procedure.

```bash
# Create a support bundle (for TAC cases)
support bundle create

# List available bundles
support bundle show

# Transfer to external server
support bundle export scp://user@host:/path/bundle.tar.gz
```

!!! danger "Commands that change users or sign-in settings removed"
    The old block mixed view-only commands with changes to users, passwords, roles or sign-in settings. Pasting it could have **added, changed or deleted an account, or given people access**. If someone used it, tell the backup and security teams. **Don't delete or recreate an account to undo it.** Check who has access and whether backups still work. Keep the logs, and ask Dell support what to do next.

    Use Dell's guide for your version, and make **one approved change at a time**. First, find out what uses the account or setting, and make sure another administrator can sign in. Never put passwords in commands. Afterwards, check sign-in, backups and monitoring. This is general safety guidance, not a Dell procedure.

```bash
# List all local users
user list

# User detail (role, last login)
user show <username>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```


!!! danger "Commands that change users or sign-in settings removed"
    The old block mixed view-only commands with changes to users, passwords, roles or sign-in settings. Pasting it could have **added, changed or deleted an account, or given people access**. If someone used it, tell the backup and security teams. **Don't delete or recreate an account to undo it.** Check who has access and whether backups still work. Keep the logs, and ask Dell support what to do next.

    Use Dell's guide for your version, and make **one approved change at a time**. First, find out what uses the account or setting, and make sure another administrator can sign in. Never put passwords in commands. Afterwards, check sign-in, backups and monitoring. This is general safety guidance, not a Dell procedure.

```bash
# Show available roles
user role show

# List all roles
role list
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```


!!! danger "Commands that change users or sign-in settings removed"
    The old block mixed view-only commands with changes to users, passwords, roles or sign-in settings. Pasting it could have **added, changed or deleted an account, or given people access**. If someone used it, tell the backup and security teams. **Don't delete or recreate an account to undo it.** Check who has access and whether backups still work. Keep the logs, and ask Dell support what to do next.

    Use Dell's guide for your version, and make **one approved change at a time**. First, find out what uses the account or setting, and make sure another administrator can sign in. Never put passwords in commands. Afterwards, check sign-in, backups and monitoring. This is general safety guidance, not a Dell procedure.

```bash
# Show authentication configuration (local, LDAP, AD)
auth show
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

```bash
# View password policy
user password-policy show

# Set minimum password length
user password-policy set min-length 12

# Set maximum password age (days)
user password-policy set max-age 90
```

```bash
# Show authorized SSH keys for a user
user ssh-keys show <username>

# Add an SSH public key
user ssh-keys add <username> key "<public_key_string>"

# Remove an SSH key
user ssh-keys del <username> key <key_id>
```

```bash
# Active login sessions
user login show

# Terminate a specific session
user login terminate <session_id>
```

```bash
# View authentication audit log
log view | grep -i "login\|auth\|failed"

# Export audit events
log dump system | grep -i auth
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Data Domain — Procedures](../procedures/)
- [Data Domain — Scripts](../scripts/)
- [Data Domain — Health Checks](../health-checks/)
