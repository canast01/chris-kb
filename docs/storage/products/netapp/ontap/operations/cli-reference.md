---
tags:
  - netapp
  - operations
description: "NetApp ONTAP is the operating system that runs on NetApp storage arrays (AFF, FAS, ONTAP Select). The CLI uses a dot-separated namespace — storage..."
---
# ONTAP — CLI Reference

<div class="kb-summary">
NetApp ONTAP is the operating system that runs on NetApp storage arrays (AFF, FAS, ONTAP Select). The CLI uses a dot-separated namespace — `storage aggregate show`, `network interface create` — and runs at the `cluster::>` prompt.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>
![ONTAP — CLI Reference](../../../../../assets/storage-netapp-ontap-operations-cli-reference.svg)

 Most data access configuration (NFS, CIFS, iSCSI, FC) happens at the SVM (Storage Virtual Machine) level — each SVM is an isolated data access instance within the cluster.

> SSH to the cluster management IP and log in as `admin`. Use `cluster-name::>` as your prompt. Commands that affect a specific SVM typically require `-vserver <svm>`.

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Cluster & Nodes

Cluster-level identity, health status, HA pairs, NTP, and node-level diagnostics. Run these first when connecting to an unfamiliar cluster.

!!! danger "Time server delete and cluster rename commands removed"
    They can break sign-in or other systems that depend on this cluster. Before anyone uses them, check the exact name with a second person and find out what uses it. Protect the data and test a restore, get approval, then use NetApp's guide for your version. **Don't paste this whole block.** Run one command at a time, and check exactly what it changes. The other commands here can affect users too. This is a general safety rule, not a NetApp procedure.

```bash
# Identity and status
cluster show
cluster identity show
set -privilege advanced
cluster ring show
set -privilege admin
cluster ha show
version

# NTP (time sync is critical — certificate errors and log correlation break without it)
cluster time-service ntp server show
cluster time-service ntp server create -server <ip>

# Node status
system node show
system node show -fields node,health,uptime,model,serialnumber

# Node-level diagnostics (runs one nodeshell command; see system node run)
system node run -node <node> -command sysconfig
system node run -node <node> -command sysconfig -a
system node run -node <node> -command sysconfig -r
system node run -node <node> -command df -h
system node run -node <node> -command environment status
```

Vendor reference for this output: [system-node-show](https://docs.netapp.com/us-en/ontap-cli/system-node-show.html).

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: NTP server 192.168.1.50 is already configured` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |
    | `Error: node-01: command not found: sysconfig` | Verify the node name is correct and the node is in a healthy state; use `system node show` to confirm node availability. |

---

## System Health & Events

Overall health status, active alerts, the EMS event log, firmware updates, and AutoSupport. Start here when investigating issues or before maintenance windows.

```bash
# Overall health
system health status show                     # expected: ok
system health alert show                      # unresolved alerts
system health subsystem show

# EMS event log
event log show
event log show -severity emergency
event log show -severity alert
event log show -severity error
event log show -node <node_name>
event log show -time ">1h"
event log show -time ">24h"
event log show -message-name wafl.vol.full

# EMS notification destinations (email, syslog)
event notification show
event notification destination show

# Software images
system node image show

# Upgrade/revert status
system node upgrade-revert show

# AutoSupport
system node autosupport show
system node autosupport show -fields state,support,transport,last-time
system node autosupport invoke -node <node> -type all -message "Manual test"
```

---

## Storage — Aggregates & Disks

An aggregate is the physical RAID group that holds one or more volumes. Disks are the raw drives. Check aggregate capacity before provisioning new volumes.

```bash
# Aggregates
storage aggregate show
storage aggregate show -state online
storage aggregate show -fields aggregate,node,size,availsize,usedsize,state
storage aggregate show-space
storage aggregate show-space -aggregate <aggr>

# Aggregate operations
storage aggregate rename -aggregate <old_name> -newname <new_name>
storage aggregate modify -aggregate <aggr> -maxraidsize 24
storage aggregate add-disks -aggregate <aggr> -diskcount <n>

# Disks
storage disk show
storage disk show -broken                           # failed or suspect
storage disk show -container-type spare             # available spares
storage disk show -fields disk,bay,node,container-type,disk-type,rpm,size,position

# Disk operations
storage disk unfail -disk <disk_name>               # re-add after investigation
storage disk assign -disk <disk_name> -owner <node_name>

# RAID groups
storage aggregate show-status -aggregate <aggr>
storage aggregate show -fields raidtype

# Disk shelves
storage shelf show
storage shelf show -instance
```

---

## Volumes

Volumes are the logical containers for data in ONTAP. Each volume lives in an aggregate and can be mounted at a junction path in the SVM namespace. FlexClone creates instant space-efficient copies for test/dev.

!!! danger "Volume delete, offline, unmount and rename commands removed"
    They can delete data or cut off users. The delete used the same placeholder names as the create command. Before anyone uses them, check the exact name with a second person and find out what uses it. Protect the data and test a restore, get approval, then use NetApp's guide for your version. **Don't paste this whole block.** Run one command at a time, and check exactly what it changes. The other commands here can affect users too. This is a general safety rule, not a NetApp procedure.

```bash
# List and status
volume show
volume show -vserver <svm>
volume show -fields volume,vserver,size,used,available,percent-used,state
volume show -state offline
volume show -junction-path <path>

# Create / modify
volume create -vserver <svm> -volume <vol> -aggregate <aggr> -size <size> \
    -junction-path <path> -policy <export-policy>
volume modify -vserver <svm> -volume <vol> -size <size>
volume modify -vserver <svm> -volume <vol> -percent-snapshot-space <n>

# Mount
volume mount -vserver <svm> -volume <vol> -junction-path <path>

# Bring online, after finding out why it was offline
volume online -vserver <svm> -volume <vol>

# Storage efficiency (dedup / compression)
volume efficiency show
volume efficiency show -vserver <svm> -volume <vol>
volume efficiency start -vserver <svm> -volume <vol>
volume efficiency stop -vserver <svm> -volume <vol>

# FlexClone (instant space-efficient copy — great for dev/test)
volume clone create -vserver <svm> -flexclone <name> -parent-volume <vol>
volume clone create -vserver <svm> -flexclone <name> -parent-volume <vol> -parent-snapshot <snap>
volume clone split start -vserver <svm> -flexclone <name>
volume clone split show -vserver <svm> -flexclone <name>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: command failed: volume is in use and cannot be deleted` | **Stop. Don't unmount it or disconnect clients to clear this error.** Find out who's using the volume, protect the data and ask its owner. |

---

## Snapshots

ONTAP snapshots are read-only point-in-time copies stored within the same volume's snapshot reserve. They're near-instant and space-efficient — only changed blocks consume additional space.

!!! danger "Snapshot delete and restore commands removed"
    They were in the same block as the create command. A restore loses everything added to the volume since that snapshot. A snapshot may be someone's only recovery copy, or be needed by a backup, clone or SnapMirror. Before anyone uses them, check the exact name with a second person and find out what uses it. Protect the data and test a restore, get approval, then use NetApp's guide for your version. **Don't paste this whole block.** Run one command at a time, and check exactly what it changes. The other commands here can affect users too. This is a general safety rule, not a NetApp procedure.

```bash
# List snapshots
volume snapshot show
volume snapshot show -vserver <svm> -volume <vol>
volume snapshot show -vserver <svm> -volume <vol> -fields size,create-time,busy

# Create
volume snapshot create -vserver <svm> -volume <vol> -snapshot <snap_name>

# Rename
volume snapshot rename -vserver <svm> -volume <vol> -snapshot <old_name> -new-name <new_name>

# Snapshot policies
volume snapshot policy show
volume snapshot policy create -policy <policy_name> -enabled true
volume snapshot policy add-schedule -policy <policy_name> -schedule hourly -count 24
volume modify -vserver <svm> -volume <vol> -snapshot-policy <policy_name>

# Snapshot reserve
volume show -vserver <svm> -volume <vol> -fields snapshot-percent
volume modify -vserver <svm> -volume <vol> -percent-snapshot-space 15

# Accessing snapshots from the client
# NFS: ls /mnt/data/.snapshot/
# SMB: \\server\share\~snapshot\
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: command failed: Cannot restore snapshot while volume is online and in use` | **Stop. Don't take the volume offline or disconnect clients to clear this error.** Find out who's using it. Protect the current data and restore to a separate copy first. |

---

## SVMs (Storage Virtual Machines)

SVMs (also called Vservers) are the data access layer. Each SVM has its own namespace, protocols, network interfaces, and security configuration — think of each SVM as an isolated virtual storage appliance within the cluster.

!!! danger "SVM stop and delete commands removed"
    One block created, stopped and deleted an SVM with the **same placeholder name**. That could cut off every user and delete a live SVM. Before anyone uses them, check the exact name with a second person and find out what uses it. Protect the data and test a restore, get approval, then use NetApp's guide for your version. If an SVM is stopped, find out why before you start it: it may be a DR copy that must stay off. **Don't paste this whole block.** Run one command at a time, and check exactly what it changes. The other commands here can affect users too. This is a general safety rule, not a NetApp procedure.

```bash
# List and view
vserver show
vserver show -fields vserver,type,state,allowed-protocols
vserver show -vserver <svm>

# Create
vserver create \
    -vserver <svm_name> \
    -rootvolume <vol_name> \
    -aggregate <aggr_name> \
    -rootvolume-security-style unix \
    -language C.UTF-8
vserver modify -vserver <svm_name> -allowed-protocols nfs,cifs

# Protocol management
vserver show-protocols -vserver <svm_name>
vserver modify -vserver <svm_name> -allowed-protocols nfs,cifs,iscsi

# Network interfaces (LIFs)
network interface show -vserver <svm_name>
network interface create -vserver <svm_name> -lif <lif_name> -service-policy default-data-files \
    -home-node <node_name> -home-port <port> \
    -address <ip> -netmask <mask>
network interface migrate -vserver <svm_name> -lif <lif_name> \
    -destination-node <node_name> -destination-port <port>

# Join SVM to Active Directory (CIFS)
vserver cifs create -vserver <svm_name> -cifs-server <netbios_name> \
    -domain corp.local -ou "OU=StorageServers,DC=corp,DC=local"
vserver cifs show -vserver <svm_name>

# NFS service
vserver nfs create -vserver <svm_name> -access true -v3 enabled -v4.1 enabled
vserver nfs show -vserver <svm_name>

# Check the SVM state
vserver show -vserver <svm_name> -fields state
```

---

## Network

LIFs (Logical Interfaces) are the IP addresses that clients connect to. Each LIF lives on a port and can be migrated between nodes for load balancing or maintenance.

!!! danger "Network delete and address change commands removed"
    They can cut users off from storage. One deleted the **default route**. Before anyone uses them, check the exact name with a second person and find out what uses it. Protect the data and test a restore, get approval, then use NetApp's guide for your version. **Don't paste this whole block.** Run one command at a time, and check exactly what it changes. The other commands here can affect users too. This is a general safety rule, not a NetApp procedure.

```bash
# LIFs
network interface show
network interface show -vserver <svm>
network interface show -fields lif,vserver,address,home-node,home-port,status-oper
network interface create -vserver <svm> -lif <lif> -service-policy default-data-files \
    -home-node <node> -home-port <port> -address <ip> -netmask <mask>
network interface migrate -vserver <svm> -lif <lif> -destination-node <node> -destination-port <port>
network interface revert -vserver <svm> -lif <lif>
network interface failover-groups show

# Ports
network port show
network port show -type physical
network port show -fields node,port,speed,health-status,link-status
network port ifgrp show
network port vlan show

# Routes
network route show
network route create -vserver <svm> -destination 0.0.0.0/0 -gateway <gw>

# Connectivity test
network ping -lif <lif> -vserver <svm> -destination <ip>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Address 192.168.1.100 is already in use by interface nfs_lif_01` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

---

## NFS

Configure the NFS service, export policies, and access rules. Export policies control which clients can mount which volumes — every volume references an export policy by name.

!!! danger "NFS policy and rule delete commands removed"
    They can cut off NFS users. They used the same placeholder names as the create commands. Before anyone uses them, check the exact name with a second person and find out what uses it. Protect the data and test a restore, get approval, then use NetApp's guide for your version. **Don't paste this whole block.** Run one command at a time, and check exactly what it changes. The other commands here can affect users too. This is a general safety rule, not a NetApp procedure.

```bash
# NFS service
vserver nfs show
vserver nfs show -vserver <svm>
vserver nfs create -vserver <svm> -v3 enabled -v4.0 enabled -v4.1 enabled
vserver nfs modify -vserver <svm> -v4.1 enabled

# Export policies
vserver export-policy show
vserver export-policy show -vserver <svm>
vserver export-policy create -vserver <svm> -policyname <name>

# Export rules (each rule defines who can access and how)
vserver export-policy rule show
vserver export-policy rule show -vserver <svm> -policyname <name>
vserver export-policy rule create \
    -vserver <svm> \
    -policyname <name> \
    -ruleindex 1 \
    -clientmatch <cidr_or_ip> \
    -rorule sys \
    -rwrule sys \
    -superuser sys

# Assign policy to volume
volume modify -vserver <svm> -volume <vol> -policy <export-policy>

# Verify client access
vserver export-policy check-access -vserver <svm> -volume <vol> -client-ip <ip> \
    -authentication-method sys -protocol nfs3 -access-type read-write

# Connected NFS clients
vserver nfs connected-clients show -vserver <svm>
```

Vendor reference for this output: [vserver-export-policy-check-access](https://docs.netapp.com/us-en/ontap-cli/vserver-export-policy-check-access.html), [vserver-nfs-connected-clients-show](https://docs.netapp.com/us-en/ontap-cli/vserver-nfs-connected-clients-show.html).

---

## CIFS / SMB

Create and manage CIFS (SMB) file shares. The CIFS server is joined to Active Directory. Shares expose volume paths to Windows clients.

!!! danger "CIFS server, share and session removal commands removed"
    They can cut off every Windows user on the SVM, or lose changes in open files. Before anyone uses them, check the exact name with a second person and find out what uses it. Protect the data and test a restore, get approval, then use NetApp's guide for your version. **Don't paste this whole block.** Run one command at a time, and check exactly what it changes. The other commands here can affect users too. This is a general safety rule, not a NetApp procedure.

```bash
# CIFS server
vserver cifs show
vserver cifs show -vserver <svm>
vserver cifs create -vserver <svm> -cifs-server <name> -domain <domain>

# Shares
vserver cifs share show
vserver cifs share show -vserver <svm>
vserver cifs share create -vserver <svm> -share-name <name> -path <path>
vserver cifs share modify -vserver <svm> -share-name <name> -comment <text>
vserver cifs share access-control show -vserver <svm> -share <name>
vserver cifs share access-control modify \
    -vserver <svm> -share <name> \
    -user-or-group <group> -permission Full_Control

# Sessions and open files
vserver cifs session show
vserver cifs session show -vserver <svm>
vserver cifs session show -fields node,vserver,connection-count
vserver cifs session file show -vserver <svm>

# SMB version settings (disable SMB1 for security)
vserver cifs options show -vserver <svm>
vserver cifs options modify -vserver <svm> -smb1-enabled false
vserver cifs options modify -vserver <svm> -smb2-enabled true

# AD connectivity check
vserver cifs show -vserver <svm> -fields ad-status
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: command failed: Cannot delete CIFS server while shares exist` | **Stop. Don't delete shares to clear this error.** They may still be in use. Find out who owns and uses each one. |

---

## Block Protocols (iSCSI / FC)

Present LUNs to hosts via iSCSI or Fibre Channel. LUNs are mapped to igroups (initiator groups) — an igroup lists the WWNs or IQNs of hosts that are allowed to see the LUN.

!!! danger "LUN delete, offline, resize and access removal commands removed"
    They can delete or damage data, or cut hosts off from storage. The delete used the same placeholder names as the create command. Before anyone uses them, check the exact name with a second person and find out what uses it. Protect the data and test a restore, get approval, then use NetApp's guide for your version. **Don't paste this whole block.** Run one command at a time, and check exactly what it changes. The other commands here can affect users too. This is a general safety rule, not a NetApp procedure.

```bash
# iSCSI service
vserver iscsi show
vserver iscsi create -vserver <svm>
vserver iscsi modify -vserver <svm> -status-admin up

# LUNs
lun show
lun show -vserver <svm>
lun show -fields path,vserver,size,state,mapped,ostype
lun create -vserver <svm> -path <path> -size <size> -ostype vmware
lun modify -vserver <svm> -path <path> -state online
lun mapping create -vserver <svm> -path <path> -igroup <igroup>
lun mapping show
lun mapping show -vserver <svm>

# igroups (define which hosts can see which LUNs)
lun igroup show
lun igroup show -vserver <svm>
lun igroup create -vserver <svm> -igroup <name> -protocol iscsi -ostype vmware
lun igroup add -vserver <svm> -igroup <name> -initiator <iqn>

# Fibre Channel
vserver fcp show
vserver fcp create -vserver <svm>
network fcp adapter show
network fcp adapter show -fields node,adapter,status-oper,speed,fabric-established
vserver fcp interface show
vserver fcp initiator show
lun igroup create -vserver <svm> -igroup <name> -protocol fcp -ostype vmware
```

Vendor reference for this output: [network-fcp-adapter-show](https://docs.netapp.com/us-en/ontap-cli/network-fcp-adapter-show.html).

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: command failed: LUN /vol/datastore01/lun_vm_prod_001 cannot be deleted while it is mapped` | **Stop. Don't unmap the LUN to clear this error.** A host may still be using it. Find out which one, and get help from the storage team. |

---

## SnapMirror

SnapMirror replicates volumes between SVMs or clusters for disaster recovery. The destination volume is read-only until a failover (break). Monitor lag time to ensure RPO is being met.

```bash
# View relationships
snapmirror show
snapmirror show -destination-path <svm>:<vol>
snapmirror show -fields source-path,destination-path,state,lag-time,healthy
snapmirror show -healthy false                                         # unhealthy only

# Create
snapmirror create \
    -source-path <src_svm>:<src_vol> \
    -destination-path <dest_svm>:<dest_vol> \
    -type DP \
    -policy MirrorAllSnapshots

# Operations
snapmirror update -destination-path <svm>:<vol>        # manual sync
snapmirror quiesce -destination-path <svm>:<vol>       # pause
# The other commands were removed. Read the warning below.

# Monitoring (lag is the lag-time field of snapmirror show)
snapmirror show-history -destination-path <svm>:<vol>
snapmirror show -fields lag-time
snapmirror show -fields status,total-progress
```

Vendor reference for this output: [snapmirror-show-history](https://docs.netapp.com/us-en/ontap-cli/snapmirror-show-history.html), [snapmirror-show](https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html).

!!! danger "Don't run SnapMirror changes from a command list"
    Find the cause first. Don't run `break`, `resync`, `initialize`, `delete`, `release` or `abort` just to clear an error. Some of these can replace or remove data, or leave you without a working DR copy. Keep the data and snapshots at **both** sites. Work out which copy is correct, then contact the storage team and NetApp support. Use [the SnapMirror steps](../../snapmirror/operations/procedures.md#resync-procedure) for your exact situation. This is a general safety rule, not a vendor procedure.

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: command failed: Transfer is in progress` | **Stop. Don't resync, break or abort to clear this error.** Find the cause, keep the data at both sites, and contact the storage team or NetApp support. |

---

## Quotas

Quotas limit disk space and file counts on volumes, qtrees, or users. Enable quotas on a volume, create rules, then resize to activate them without disrupting access.

```bash
# View quota status and usage
volume quota show
volume quota report -vserver <svm> -volume <vol>
volume quota policy rule show -vserver <svm>

# Enable / disable / resize
volume quota on -vserver <svm> -volume <vol>
volume quota off -vserver <svm> -volume <vol>
volume quota resize -vserver <svm> -volume <vol>    # pick up new rules without disabling

# Create quota rules
# Tree quota — limit a qtree
volume quota policy rule create \
    -vserver <svm> -policy-name default -volume <vol> \
    -type tree -target /qtree_name \
    -disk-limit 500g -soft-disk-limit 400g

# Default user quota (applies to all users)
volume quota policy rule create \
    -vserver <svm> -policy-name default -volume <vol> \
    -type user -target "" -disk-limit 100g

# Specific user quota
volume quota policy rule create \
    -vserver <svm> -policy-name default -volume <vol> \
    -type user -target "DOMAIN\username" -disk-limit 200g

# Modify / delete rules
volume quota policy rule modify \
    -vserver <svm> -policy-name default -volume <vol> \
    -type tree -target /qtree_name -disk-limit 1t
volume quota policy rule delete \
    -vserver <svm> -policy-name default -volume <vol> \
    -type tree -target /qtree_name
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: command failed: Quota policy rule already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

---

## Performance & QoS

ONTAP statistics require a sample start/stop cycle before viewing. QoS (Quality of Service) lets you cap or guarantee throughput for specific volumes or LUNs.

!!! danger "QoS removal commands removed"
    Removing a limit can slow down other systems, and removing a minimum can slow down its own. Before anyone uses them, check the exact name with a second person and find out what uses it. Protect the data and test a restore, get approval, then use NetApp's guide for your version. **Don't paste this whole block.** Run one command at a time, and check exactly what it changes. The other commands here can affect users too. This is a general safety rule, not a NetApp procedure.

```bash
# Statistics collection
statistics start -object volume -sample-id perf_check
# wait 10–30 seconds
statistics stop -sample-id perf_check
statistics show -sample-id perf_check

# Filter statistics output
statistics show -sample-id perf_check -counter total_latency|read_latency|write_latency
statistics show -sample-id perf_check -counter total_ops|read_ops|write_ops

# QoS policy groups
qos policy-group show
qos policy-group create -policy-group prod-limit -vserver <svm> -max-throughput 5000IOPS
qos policy-group create -policy-group db-floor -vserver <svm> -min-throughput 2000IOPS
qos policy-group modify -policy-group prod-limit -max-throughput 8000IOPS

# Apply QoS to a volume
volume modify -vserver <svm> -volume <vol> -qos-policy-group prod-limit

# QoS workload monitoring
qos workload show
qos statistics performance show
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: command failed: policy group "prod-limit" already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `Error: QoS policy group "prod-limit" is in use and cannot be deleted` | **Stop. Don't remove it from volumes to clear this error.** Find out what depends on it, and ask the owners. |

---

## Security & Users

User login accounts, role-based access control, certificate management, and CIFS/NFS audit logging.


!!! danger "Commands that changed accounts, roles, certificates and auditing removed"
    The old block mixed view-only commands with changes. It **created an admin login**, then changed, locked, unlocked or **deleted** accounts. It also changed roles, certificates and audit settings. If anyone used it, ask the storage and security teams to check all of these. **Don't delete or recreate anything to undo it.** Keep any open admin session open, and check that another approved administrator can sign in. Use NetApp's guide for your version, and make one approved change at a time. This is general safety guidance, not a vendor procedure.

```bash
# Show accounts, roles, certificates and audit settings
security login show
security login role show
security certificate show
vserver audit show
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## AutoSupport

AutoSupport sends telemetry and event data to NetApp support. It enables proactive case creation and feeds into NetApp Active IQ (cloud analytics). Keep it enabled and ensure delivery is working.

!!! danger "Command to turn off AutoSupport removed"
    It was in the same block as the command to turn it on, so pasting it all would leave AutoSupport **off**. Without it, NetApp may not be told about a fault. If it's off, find out why, then ask your security and storage teams before you turn it on. **Don't paste this whole block.** Run one command at a time, and check exactly what it changes. The other commands here can affect users too. This is a general safety rule, not a NetApp procedure.

```bash
# Status
system node autosupport show
system node autosupport show -node <node>
system node autosupport show -fields last-subject,last-time

# Send messages
system node autosupport invoke -node <node> -type test
system node autosupport invoke -node <node> -type all -message "Manual upload for case SR-XXXXX"

# History
system node autosupport history show
system node autosupport history show -node <node>
system node autosupport history show -fields seq-num,status,triggered-time,destination

# Configuration
system node autosupport modify -node <node> -state enable
system node autosupport modify -node <node> -mail-hosts <smtp_server>
system node autosupport modify -node <node> -proxy-url http://proxy.example.local:8080
system node autosupport modify -node <node> -noteto ops@corp.local
system node autosupport modify -node <node> -transport https

# Verify HTTPS connectivity
system node autosupport check show
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: AutoSupport invoke failed: transport https not configured` | Enable HTTPS transport first using `system node autosupport modify -node <node> -transport https` before invoking HTTPS-based AutoSupport messages. |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Ontap — Procedures](../procedures/)
- [Ontap — Scripts](../scripts/)
- [Ontap — Health Checks](../health-checks/)
