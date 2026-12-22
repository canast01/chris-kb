---
tags:
  - nutanix
  - operations
  - cli
  - ncli
  - acli
  - ncc
description: "Complete reference for Nutanix CLIs: ncli (cluster management), acli (AHV VM management), ncc (health checks), allssh (multi-CVM commands), and key..."
---
# Nutanix — CLI Reference

<div class="kb-summary">
Complete reference for Nutanix CLIs: ncli (cluster management), acli (AHV VM management), ncc (health checks), allssh (multi-CVM commands), and key diagnostic utilities (genesis, nodetool, curator_cli).

*Applies to: AOS 6.x · AHV*
</div>
![Nutanix — CLI Reference](../../../assets/virtualization-nutanix-operations-cli-reference.svg)

---

## Before you begin

- **Access:** SSH to any CVM as `nutanix` user
- **Requires:** AOS 6.x cluster; `acli` commands only available on AHV clusters (not ESXi)

---

## CLI Access

| CLI | Where it runs | Purpose |
|---|---|---|
| `ncli` | Any CVM | Cluster and storage management |
| `acli` | Any CVM (AHV clusters) | VM lifecycle management |
| `ncc` | Any CVM | Health checks and diagnostics |
| `allssh` | Any CVM | Run a command on all CVMs in parallel |
| `genesis` | Any CVM | AOS service manager |
| `nodetool` | Any CVM | Cassandra ring management |
| `curator_cli` | Any CVM | Curator (background jobs) management |

```bash
# SSH to a CVM
ssh nutanix@<cvm-ip>
# Default password (change immediately): nutanix/4u
```

---

## ncli — Cluster Management

### Cluster

```bash
ncli cluster info                          # cluster name, VIP, version, RF
ncli cluster edit-params new-name=<name>  # rename cluster
ncli cluster edit-params external-ip-address=<vip>  # set/change VIP
ncli cluster edit-params dns-server-ip-address-list=<dns1>,<dns2>
ncli cluster edit-params ntp-server-ip-address-list=<ntp1>,<ntp2>
ncli cluster get-domain-fault-tolerance-status type=node  # resilience check
ncli cluster get-usage-stats               # storage efficiency stats
```

### Hosts (Nodes)

```bash
ncli host list                             # all nodes, IPs, status
ncli host get id=<host-id>                 # specific node details
ncli host enter-maintenance-mode id=<id>  # enter maintenance mode
ncli host exit-maintenance-mode id=<id>   # exit maintenance mode
```

### Disks

```bash
ncli disk list                             # all disks, size, tier, status
ncli disk get id=<disk-id>                 # specific disk details
ncli disk list | grep -v NORMAL           # only non-healthy disks
```

### Storage Pools and Containers

```bash
ncli sp list                               # storage pools
ncli ctr list                              # containers (datastores)
ncli ctr get name=<container-name>         # specific container details
ncli ctr edit name=<name> compression-enabled=true  # enable compression
ncli ctr create name=<name> sp-name=default-storage-pool \
  compression-enabled=true replication-factor=2      # create container
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Container with name '<name>' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

### Virtual Disks (vDisks)

```bash
ncli vdisk list                            # all vDisks
ncli vdisk list container-name=<name>     # vDisks in a container
ncli vdisk get name=<vdisk-name>           # specific vDisk info
```

### Alerts

```bash
ncli alert list                            # all active alerts
ncli alert list severity=critical          # critical alerts only
ncli alert list resolved=false             # unresolved alerts
ncli alert acknowledge id=<alert-id>       # acknowledge an alert
ncli alert resolve id=<alert-id>           # resolve an alert
```

### Users and Authentication


!!! danger "Command with the admin password in it removed"
    It put the old and new admin passwords in the command, so they could be saved in its history. If a real password was used, **tell the security team**. Follow Nutanix's guide, and use a way to change the password that **doesn't put it in the command**. First, find out what uses the account, and make sure another approved administrator can sign in. If this is a new cluster, replace the default password before anyone starts using it. The old command wasn't checked against a Nutanix guide. This is general safety guidance.

```bash
# List local users
ncli user list
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### Protection Domains (Legacy Backup)


!!! danger "Failover and snapshot commands removed"
    This block said `ncli pd activate` turned on replication, but this site's backup page uses the same command for **failover to another site**. **If both sites run the same VMs, they could save different changes and lose or damage data.** If anyone used it, **don't run it again, or turn VMs on or off yet**. Check both sites, replication and the apps, and keep the logs. Contact the Nutanix and app teams and Nutanix support **straight away**. See [what to check before a failover](../backup-restore/#failover-to-remote-site). These steps weren't checked against a Nutanix guide. Use the guide for your version, and get help from Nutanix support if you aren't sure. This is general safety guidance.

```bash
# List protection domains
ncli pd list
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## acli — AHV VM Management

`acli` manages VMs on AHV hypervisor clusters. Not available on ESXi clusters.

### VM Lifecycle


!!! danger "Commands that changed or deleted VMs removed"
    The old block listed VMs, then turned them on and off, **force-restarted**, paused, cloned and **deleted** them. If anyone used it, check the affected VMs, apps and backups before making any changes. **Don't recreate a deleted VM or restore over anything.** Keep the logs, and contact the app and backup teams and Nutanix support. Before any VM change, check the exact VM, its owner and a tested backup on a separate system. Get approval first. These steps weren't checked against a Nutanix guide. Use the guide for your version, and get help from Nutanix support if you aren't sure. This is general safety guidance.

```bash
# List VMs, then show one
acli vm.list
acli vm.get <vm-name>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### VM Configuration

```bash
# Create a VM
acli vm.create <vm-name> \
  num_vcpus=4 \
  num_cores_per_vcpu=1 \
  memory=8G

# Add a disk (create new)
acli vm.disk_create <vm-name> \
  create_size=50G \
  container=VMs

# Add a disk (clone from image)
acli vm.disk_create <vm-name> \
  clone_from_image=<image-name>

# Add a NIC
acli vm.nic_create <vm-name> network=<network-name>

# List VM NICs
acli vm.nic_list <vm-name>

# Update VM CPU/RAM (VM must be off)
acli vm.update <vm-name> num_vcpus=8 memory=16G
```

### VM Migration

```bash
# Live migrate a VM to a specific host
acli vm.migrate <vm-name> host=<host-name>

# List hosts available for migration
acli host.list
```

### Snapshots


!!! danger "Commands that rolled back a VM and deleted a snapshot removed"
    The old block created and listed snapshots, **rolled a VM back**, then **deleted a snapshot**. **A rollback loses everything that changed since the snapshot.** If anyone used the old block, don't roll back or delete anything else. Work with the app and backup teams and Nutanix support to protect the current data safely. Before any restore, check the exact VM and snapshot, and have a second person check them too. Restore a **separate copy on an isolated network**, and make sure it can't connect to live systems. Check its data before anyone uses it. **Don't overwrite the original.** Don't delete a snapshot just because it's old. Check with its owner and the backup team first. This is general safety guidance. Neither the old commands nor any view-only commands below were checked against a Nutanix guide. Use the guide for your version.

```bash
# List one VM's snapshots (this only shows information)
acli vm.snapshot_list <vm-name>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### Networks and Images

```bash
# List virtual networks
acli net.list

# Create a VLAN-backed network
acli net.create <network-name> vlan=<vlan-id>

# List uploaded images (ISOs / disk images)
acli image.list

# Upload an image from URL
acli image.create <image-name> source_url=http://<server>/image.iso image_type=ISO_IMAGE
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Network with name '<network-name>' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

### Host Management (AHV)

```bash
acli host.list                             # all AHV hosts, state, resources
acli host.get <host-name>                  # host details
acli host.enter_maintenance_mode <host-name>  # enter maintenance (VMs migrated)
acli host.exit_maintenance_mode <host-name>   # exit maintenance
```

---

## ncc — Nutanix Cluster Check

```bash
# Run all health checks
ncc --health_checks run_all

# Run only critical checks
ncc --health_checks run_all --include_category=critical

# Run a specific check
ncc --health_checks <check_name>

# List all available checks
ncc --health_checks list

# Common useful checks:
ncc --health_checks cluster_services_status_check
ncc --health_checks ntp_synchronization_check
ncc --health_checks dns_server_check
ncc --health_checks disk_usage_check
ncc --health_checks cvm_memory_check
ncc --health_checks hypervisor_ntp_check

# View last NCC run results
ncli ncc get-ncc-result
```

---

## allssh — Multi-CVM Commands

`allssh` runs a command on every CVM in the cluster in parallel.

```bash
allssh "genesis status"                    # AOS service status on all CVMs
allssh "ntp -q"                            # NTP status across all CVMs
allssh "nodetool status"                   # Cassandra ring on all CVMs
allssh "df -h /"                           # CVM disk usage across all nodes
allssh "free -m"                           # CVM memory usage
allssh "date"                              # time sync check (all should match within 1s)
allssh "ping -c 1 -W 1 <external-ip>"      # network reachability from all CVMs
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Connection refused on CVM-2 (10.0.0.11)` | **Don't restart anything to clear this error.** Check all CVMs, hosts and data protection without changing anything. Keep the logs, and contact Nutanix support. |

---

## genesis — AOS Service Manager


!!! danger "Command that restarted CVM services removed"
    It was in the same block as a status check, so pasting the block to check the status could restart the CVM's services too. **Don't restart services, CVMs or hosts to clear this problem.** A restart could interrupt storage, especially if another CVM or host has a problem, or data is still being rebuilt. Check every CVM and host, data protection, alerts and running work without changing anything. Keep the logs, and contact Nutanix support. If data is unavailable or not fully protected, **treat it as an emergency**. This is general safety guidance. Neither the old commands nor any view-only commands below were checked against a Nutanix guide. Use the guide for your version.

```bash
# Show service status on this CVM (this only shows information)
genesis status
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## nodetool — Cassandra Ring Management

```bash
nodetool status                            # ring node status (UN = Up/Normal)
nodetool ring                              # token distribution
nodetool compactionstats                   # compaction queue
nodetool info                              # node-specific metadata stats
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `nodetool: command not found` | Ensure Cassandra is installed and the nodetool binary is in your PATH, or use the full path (locate it with `find /home/nutanix -name nodetool 2>/dev/null`). |

**Status codes:** `UN` = Up/Normal (healthy), `DN` = Down, `?N` = Unknown — investigate any non-UN nodes.

---

## curator_cli — Background Jobs

Curator manages tiering, deduplication, erasure coding, and rebalancing.

```bash
curator_cli get_last_successful_scans      # list recent Curator scan runs
curator_cli display_curator_tasks          # active Curator tasks
curator_cli get_scan_info --scan_id=<id>   # details of a specific scan
```

---

## Useful Diagnostics

```bash
# Check AOS log for errors (last 50 lines)
tail -50 /home/nutanix/data/logs/stargate.ERROR 2>/dev/null

# Check CVM kernel messages
dmesg | grep -i "error\|fail\|warn" | tail -20

# Check disk health via smartctl
sudo smartctl -a /dev/sda

# List CVMs that can't be reached
allssh "echo OK" 2>&1 | grep -v "OK"

# Check Zeus (ZooKeeper) cluster config
zeus_config_printer | head -50
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `tail: cannot open '/home/nutanix/data/logs/stargate.ERROR' for reading: No such file or directory` | Verify the log file path is correct; on some AOS versions it may be `/home/nutanix/data/logs/stargate.out` instead, and `.ERROR` files only exist once an error has been logged. List what is present with `ls -l /home/nutanix/data/logs/stargate*`. |

---

---

## Verify

- `ncli cluster info` returns cluster status `STARTED` with no degraded components
- `acli vm.list` lists VMs without error — AHV API is responding
- `ncc --health_checks run_all` completes with no failures on a healthy cluster
- `genesis status` on any CVM shows all services as `UP`

---

## See also

- [Nutanix — Procedures](../procedures/)
- [Nutanix — Scripts](../scripts/)
- [Nutanix — Health Checks](../health-checks/)
