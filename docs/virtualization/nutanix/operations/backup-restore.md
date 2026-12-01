---
tags:
  - nutanix
  - operations
  - backup
  - restore
description: "Nutanix native snapshot-based protection, Protection Domain replication to a remote cluster, Prism Central DR policies, and integration with Veeam and..."
---
# Nutanix — Backup & Restore

<div class="kb-summary">
Nutanix native snapshot-based protection, Protection Domain replication to a remote cluster, Prism Central DR policies, and integration with Veeam and HYCU for VM-level backup and restore.

*Applies to: AOS 6.x · AHV*
</div>
![Nutanix — Backup & Restore](../../../assets/virtualization-nutanix-operations-backup-restore.svg)

---

## Before you begin

- **Access:** Prism Element admin (for PD/local snapshots); Prism Central admin (for DR policies)
- **Networking:** Remote site must be reachable on TCP port 2009 from source CVMs
- **Licensing:** Nutanix DR (PC-managed) requires Nutanix Pro or Ultimate license

---

## Backup Approaches

| Approach | Granularity | RPO | Licence |
|---|---|---|---|
| Protection Domain (legacy) | VM group | Hourly | Included with AOS |
| Nutanix DR (PC-managed) | Per VM or category | Minutes | Pro/Ultimate |
| Veeam for AHV | Per VM | Minutes | Veeam licence |
| HYCU | Per VM / app | Minutes | HYCU licence |
| Nutanix Objects + script | Data-only | Hours | Objects licence |

---

## Native Snapshots (Local — No Replication)

Local snapshots protect against accidental deletion or corruption, not node failure.

```bash
# Create a crash-consistent snapshot
acli vm.snapshot_create <vm-name> snapshot_name=pre-change-$(date +%Y%m%d)

# Create app-consistent snapshot (requires NGT installed)
acli vm.snapshot_create <vm-name> \
  snapshot_name=<snap-name> \
  vm_consistency_type=APPLICATION_CONSISTENT

# List snapshots
acli vm.snapshot_list <vm-name>

# Restore (VM must be off)
acli vm.off <vm-name>
acli vm.snapshot_revert <vm-name> snapshot_name=<snap-name>
acli vm.on <vm-name>

# Delete snapshot to free space
acli vm.snapshot_delete <vm-name> snapshot_name=<snap-name>
```


```text title="Expected output"
Creating snapshot for VM 'prod-db-01'...
Snapshot 'pre-change-20240115' created successfully.
UUID: 00051234-1234-1234-1234-123456789abc

Creating application-consistent snapshot for VM 'prod-db-01'...
Snapshot 'pre-change-appcons' created successfully.
UUID: 00051235-5678-5678-5678-567890123def

VM 'prod-db-01' snapshots:
  pre-change-20240115 (crash-consistent) — Size: 2.3 GB — Created: 2024-01-15 14:22:33
  pre-change-appcons (application-consistent) — Size: 2.3 GB — Created: 2024-01-15 14:23:18

Powering off VM 'prod-db-01'...
VM 'prod-db-01' powered off.

Reverting VM 'prod-db-01' to snapshot 'pre-change-appcons'...
Snapshot revert completed successfully.

Powering on VM 'prod-db-01'...
VM 'prod-db-01' powered on.

Deleting snapshot 'pre-change-20240115'...
Snapshot deleted successfully. Freed 2.3 GB.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: VM must be powered off before reverting snapshot` | Power off the VM with `acli vm.off <vm-name>` before running snapshot_revert. |
    | `Error: NGT not installed on VM for APPLICATION_CONSISTENT snapshots` | Install Nutanix Guest Tools on the VM or use crash-consistent snapshots instead. |
    | `Error: Snapshot 'pre-change-appcons' not found` | Verify the snapshot name exists by running `acli vm.snapshot_list <vm-name>` and use the exact name from the output. |
---

## Protection Domains (Replication to Remote Cluster)

Protection Domains (PDs) group VMs, take coordinated snapshots, and replicate to a remote Nutanix cluster.

### Setup Remote Site

```bash
# Configure the remote cluster as a remote site
ncli remote-site create name=<dr-site-name> \
  address-list=<remote-cvm-ip>
  
# Verify connectivity
ncli remote-site ping name=<dr-site-name>
```


```text title="Expected output"
Remote site 'dr-site-prod' created successfully with UUID: 12345678-1234-1234-1234-123456789abc
  Address: 192.168.50.29
  Status: Created

Pinging remote site 'dr-site-prod' (192.168.50.29)...
Response time: 45ms
Remote site is reachable and responding
Connection status: HEALTHY
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid address format for remote site` | Verify the remote CVM IP is valid and reachable; use `ping <remote-cvm-ip>` to test connectivity first. |
    | `Error: Remote site 'dr-site-prod' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `Error: Connection timeout - unable to reach remote site at 192.168.50.29` | Confirm network connectivity between clusters, check firewall rules allow port 2009, and verify the remote CVM IP address is correct. |
### Create and Configure Protection Domain

```bash
# Create PD
ncli pd create name=<pd-name>

# Add VMs
ncli pd add-vms name=<pd-name> vm-names=vm1,vm2,vm3

# Schedule snapshots with replication
# Every 3600 seconds (1 hour); keep 24 local copies
ncli pd set-schedule name=<pd-name> \
  app-consistent=false \
  every-nth=3600 \
  num-snaps-to-retain=24 \
  remote-site-list=<dr-site-name>

# Take an immediate snapshot and replicate
ncli pd snapshot name=<pd-name>
```


```text title="Expected output"
Protection Domain created successfully with UUID: 00051234-1234-1234-1234-123456789abc
Name: prod-db-pd
State: ACTIVE

VMs added to Protection Domain prod-db-pd:
  vm1 (UUID: 00051111-1111-1111-1111-111111111111)
  vm2 (UUID: 00052222-2222-2222-2222-222222222222)
  vm3 (UUID: 00053333-3333-3333-3333-333333333333)

Schedule configured for Protection Domain prod-db-pd:
  Snapshot interval: 3600 seconds (1 hour)
  Snapshots to retain: 24
  App-consistent: false
  Remote replication site: dr-site-prod
  Next scheduled snapshot: 2024-01-15 14:30:00 UTC

Snapshot initiated for Protection Domain prod-db-pd
Snapshot UUID: 00054444-4444-4444-4444-444444444444
Replication to dr-site-prod in progress...
Replication completed successfully
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Protection Domain '<pd-name>' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `Error: VM 'vm1' not found or not accessible` | Verify VM names are correct and the Prism user has permissions to access those VMs. |
    | `Error: Remote site '<dr-site-name>' is not reachable or not configured` | Confirm the DR site is registered in Prism and network connectivity exists between clusters. |
### Monitor Replication

```bash
ncli pd get name=<pd-name>         # PD status, last snapshot, replication state
ncli pd ls-snapshots name=<pd-name>   # list snapshots (local + remote)

# Check replication transfer progress
ncli pd get name=<pd-name> | grep -i "replication\|bytes"
```


```text title="Expected output"
Protection Domain: prod-db-pd
                              UUID: 12a4f8c9-3e2b-47d1-9c5a-8f2e1d3b4c6a
                        Description: Production Database Protection Domain
                    Active: true
                    Metro Avail: false
                    Backup Enabled: true
                    Last Snapshot Time: 2024-01-15 14:32:18
                    Replication State: Active
                    Remote Site: dr-cluster-01
                    Bytes Protected: 2.847 TB
                    Replication Bytes Transferred: 2.847 TB
                    Replication Bytes Remaining: 0 B
                    Replication Transfer Rate: 0 B/s
                    Last Replication Time: 2024-01-15 14:35:42

Snapshot UUID                            Creation Time           Expiration Time
12a4f8c9-3e2b-47d1-9c5a-8f2e1d3b4c6a    2024-01-15 14:32:18     2024-02-14 14:32:18
8f2e1d3b-4c6a-12a4-f8c9-3e2b47d19c5a    2024-01-14 14:30:05     2024-02-13 14:30:05
3e2b47d1-9c5a-8f2e-1d3b-4c6a12a4f8c9    2024-01-13 14:28:52     2024-02-12 14:28:52
...

Replication State: Active
Bytes Protected: 2.847 TB
Replication Bytes Transferred: 2.847 TB
Replication Bytes Remaining: 0 B
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Protection Domain <pd-name> not found` | Verify the PD name with `ncli pd ls` and use the exact name from the output. |
    | `Error: Connection refused (10.0.0.1:9440)` | Ensure the Nutanix cluster is reachable and ncli is configured with correct cluster credentials via `ncli -h <cluster-ip>`. |
### Failover to Remote Site


!!! danger "Failover commands removed"
    They activated the VMs at the other site, then turned them on. **They never checked that the original VMs were off and couldn't restart.** If both copies run, they could save different changes and lose or damage data. **If you can't reach the original site, that doesn't prove its VMs are off.** Get the app, network and storage teams, and Nutanix support, to help before you switch sites. If both copies might be running, **treat it as an emergency**. Keep the logs, and let the incident lead and Nutanix support decide what to stop. Don't delete, restore or sync anything. These steps weren't checked against a Nutanix guide. Use the guide for your version, and get help from Nutanix support if you aren't sure. This is general safety guidance.

```d2
direction: down

start: "A switch between sites is needed" {shape: rectangle}
guide: "Choose the approved guide for your\nreplication tool and exact version" {shape: rectangle}
protect: "Protect the data at both sites\nDon't delete snapshots or resync" {shape: rectangle}
off: "Is the copy you're leaving stopped, or fully\ncut off from users and storage?" {shape: diamond}
data: "Is the final copy confirmed, or has the data owner\naccepted in writing what will be lost?" {shape: diamond}
help: "Don't switch sites\nGet help from the incident lead and vendor" {shape: rectangle}
go: "Follow the approved guide\nHave the owners check the data" {shape: rectangle}
keep: "Don't resync until you know which data it will\nreplace, and the data owner has approved it" {shape: rectangle}

start -> guide -> protect -> off
off -> help: "No or not sure"
off -> data: "Yes"
data -> help: "No or not sure"
data -> go: "Yes"
help -> off: "Check again with their help"
go -> keep
```

---

## Nutanix DR (Prism Central — Policy-Based)

Nutanix DR replaces Protection Domains for new deployments. Managed entirely from Prism Central.

### Create a Recovery Plan

```text
Prism Central → Data Protection → Recovery Plans → Create Recovery Plan
  Source cluster: <primary>
  Target cluster: <dr-site>
  Network mappings: map source VLANs to DR VLANs
  Boot order: define VM startup sequence (DB before App before Web)
```

### Create a Protection Policy

```text
Prism Central → Data Protection → Protection Policies → Create
  Primary location: <primary cluster>
  Recovery location: <dr cluster>
  RPO: 1 hour (minimum: 1 minute with async replication)
  Retention: local 24 snapshots, remote 7 days
  Assign categories: tag VMs with the policy category
```

### Assign VMs to Policy

```text
Prism Central → VMs → select VMs → Manage Categories
  Add category: ProtectionPolicy=<policy-name>
```

VMs with the category are automatically protected by the policy.

### Test Failover (Non-Disruptive)

```text
Prism Central → Recovery Plans → select plan → Test Failover
  Target: DR cluster
  Power on VMs: Yes (in test network, isolated)
  Review results, then clean up test VMs
```

---

## Veeam Backup & Replication for AHV

Veeam uses the Nutanix AHV Backup Proxy (a Veeam-provided VM on AHV) to back up VMs via the AOS snapshot API.

### Architecture

```text
Veeam Backup Server → Nutanix AHV Backup Proxy VM → AOS API → VM Snapshots
                    ↓
              Veeam Backup Repository (NFS/SMB/S3/dedup appliance)
```

### Initial Setup

```text
1. Deploy Veeam AHV Backup Proxy OVA on the Nutanix cluster
2. In Veeam Backup & Replication:
   Backup Infrastructure → Managed Servers → Add Server
   Type: Nutanix AHV
   Address: <Prism Element IP>
   Credentials: Nutanix admin

3. Configure backup repository (target storage for backups)

4. Create backup job:
   Backup Jobs → New Job → Virtual Machine
   Select VMs or categories
   Backup repository: <configured repo>
   Schedule: daily at 02:00
   Retention: 14 days
```

### Restore Options

- **Full VM restore**: Veeam → Restores → select backup → Restore entire VM
- **Disk restore**: restore individual vDisks to a VM
- **File-level restore**: Windows: Veeam Explorer; Linux: mount backup as NFS

---

## HYCU for Nutanix

HYCU is a purpose-built backup solution for Nutanix with direct AOS API integration.

```text
1. Deploy HYCU appliance from Nutanix Marketplace or OVA
2. Connect to Nutanix cluster: HYCU UI → Sources → Add
3. Assign targets (S3, NFS, SMB) → Targets → Add
4. Create backup policies and assign to VMs or categories
5. Schedule: daily full or incremental
```

HYCU supports application-aware backup (Exchange, SQL, Oracle) without agents by leveraging NGT VSS integration.

---

## Restore Runbook

### Restore a VM from Nutanix Snapshot

```bash
# List available snapshots
acli vm.snapshot_list <vm-name>

# Restore (clone from snapshot to avoid overwriting original)
acli vm.clone <vm-name> \
  clone_vm_name=<vm-name>-restored \
  snapshot_name=<snap-name>

# OR revert in place (destructive — VM must be off)
acli vm.off <vm-name>
acli vm.snapshot_revert <vm-name> snapshot_name=<snap-name>
acli vm.on <vm-name>
```


```text title="Expected output"
acli vm.snapshot_list prod-web-01
  Snapshot UUID                            | Snapshot Name        | Created (UTC)           | Size (GB)
  12a4f8c9-7e2b-4d61-9c3a-5b8e1f2d9c4a    | daily-2024-01-15     | 2024-01-15 02:30:45     | 245.6
  3f7d2e1c-9a4b-5c8f-1d6e-7a9c2b5f8e3d    | daily-2024-01-14     | 2024-01-14 02:30:12     | 243.2
  8c5a1f9e-3d7b-4c2a-6e9f-1b4d7a2c5e8f    | weekly-2024-01-08    | 2024-01-08 03:15:22     | 238.9

acli vm.clone prod-web-01 clone_vm_name=prod-web-01-restored snapshot_name=daily-2024-01-15
Cloning VM from snapshot...
Clone task UUID: 7f3e8c1a-9d2b-5f4c-1a6e-3c7b9e2d5a8f
Clone completed successfully. New VM: prod-web-01-restored

acli vm.off prod-web-01
Powering off VM...
VM powered off successfully.

acli vm.snapshot_revert prod-web-01 snapshot_name=daily-2024-01-15
Reverting VM to snapshot daily-2024-01-15...
Revert completed successfully.

acli vm.on prod-web-01
Powering on VM...
VM powered on successfully.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: VM prod-web-01 is powered on. Cannot revert snapshot on running VM.` | Power off the VM with `acli vm.off <vm-name>` before attempting snapshot revert. |
    | `Error: Snapshot daily-2024-01-15 not found for VM prod-web-01.` | Verify the snapshot name exists by running `acli vm.snapshot_list <vm-name>` and use the exact snapshot name from the output. |
### Restore a VM from Protection Domain


!!! danger "Restore command removed"
    It also restored the VM's **network settings**. If the original VM is still running, both could use the **same address**, and apps could use the wrong copy. First, check the exact VM and restore point, protect the current data, and get approval from the app, backup and network teams. Restore a **separate copy on an isolated network**, and make sure it can't connect to live systems. Check its data before anyone uses it. **Don't overwrite or delete the original.** These steps weren't checked against a Nutanix guide. Use the guide for your version, and get help from Nutanix support if you aren't sure. This is general safety guidance.

---

## Verify

- **Snapshot present:** `acli vm.snapshot_list <vm-name>` shows expected snapshots
- **Replication healthy:** `ncli pd get name=<pd-name>` shows last successful replication timestamp within RPO window
- **Restored VM reachable:** ping and application-level test after restore
- **Storage not over capacity:** `ncli ctr list` shows < 70% used after snapshot creation

---

## See also

- [Nutanix — Procedures](../procedures/)
- [Nutanix — Common Issues](../../troubleshooting/common-issues/)
- [Nutanix — Health Checks](../health-checks/)
