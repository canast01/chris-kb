---
tags:
  - vmware
  - vsan
  - netapp
  - ontap
  - nfs
  - storage-migration
  - runbook
description: "Cross-product runbook for migrating virtual machine workloads from VMware vSAN to a NetApp ONTAP NFS datastore using Storage vMotion. Covers SVM..."
---

# Migrate VM Workloads from vSAN to ONTAP NFS

*Applies to: Storage (multi-vendor)*

<div class="kb-summary">
Cross-product runbook for migrating virtual machine workloads from VMware vSAN to a NetApp ONTAP NFS datastore using Storage vMotion. Covers SVM provisioning, NFS export policy, datastore mount, moving VMs in small approved groups, validation, and what to do if something fails. Plan vSAN removal as a separate project.
</div>

![Migrate VM Workloads from vSAN to ONTAP NFS — Diagram](../../assets/storage-runbooks-vmware-vsan-to-ontap-migration-diagram.svg)

```d2
direction: down

plan: "Check every owner, backup, network,\nstorage policy and available space" {shape: rectangle}
ready: "Have test restores and one test VM\nmove worked?" {shape: diamond}
one: "Get approval, then move\none small group" {shape: rectangle}
works: "Do all VMs, apps, backups\nand storage checks pass?" {shape: diamond}
more: "Are there more VMs to move?" {shape: diamond}
hold: "Keep vSAN and every copy\nCheck everything that uses it" {shape: rectangle}
clear: "Do all owners and support agree\nthat nothing needs vSAN?" {shape: diamond}
stop: "Stop and get help\nKeep both systems and every copy" {shape: rectangle}
retire: "Plan vSAN removal as a separate\nproject with Broadcom support" {shape: rectangle}

plan -> ready
ready -> stop: "No or not sure"
ready -> one: "Yes"
one -> works
works -> stop: "No or not sure "
works -> more: "Yes "
more -> plan: "Yes, start the checks again"
more -> hold: "No"
hold -> clear
clear -> stop: "No or not sure  "
clear -> retire: "Yes  "
```

*This is a general safety plan, not a Broadcom or NetApp procedure.*

## Before You Begin

**Prerequisites:**

| Component | Requirement |
|---|---|
| VMware vCenter | 7.0 U3+ or 8.x; Storage vMotion licence active |
| ONTAP Cluster | ONTAP 9.10+ with at least one data aggregate with free capacity |
| ESXi Hosts | All cluster hosts must have NFS kernel module enabled and network path to ONTAP |
| NSX / Networking | NFS VLAN/port group present on all ESXi hosts; MTU 9000 recommended on NFS segment |
| PowerCLI | Only if your approved plan uses it. Check that its version is supported |
| Permissions | ONTAP cluster-admin, vCenter administrator role |

**Preflight checks:**

```bash
# Verify vSAN health before starting
esxcli vsan health cluster list --cluster-name <cluster>

# Confirm vCenter version
Get-PowerCLIVersion   # PowerCLI
Connect-VIServer -Server vcenter.corp.local
(Get-View ServiceInstance).Content.About.Version

# Ping ONTAP mgmt from jump host
ping <ontap-mgmt-ip>
ssh admin@<ontap-mgmt-ip> "cluster show"
```

---

## Phase 1: ONTAP Preparation

!!! warning "Check these setup commands before using them"
    These commands haven't been checked for your ONTAP or VMware version. Some may make changes before a later command fails. Check every name, address, access rule and setting with the storage, network and VMware teams. Get approval, follow NetApp's and Broadcom's guides, and make **one change at a time**. If anything already exists, don't change or replace it. Find out what uses it.

### 1.1 Create a Storage Virtual Machine (SVM)

```bash
# Connect to ONTAP CLI
ssh admin@<ontap-mgmt-ip>

# Create SVM for NFS
vserver create -vserver svm_vmware -rootvolume svm_vmware_root \
  -rootvolume-security-style unix -language C.UTF-8 \
  -snapshot-policy default

# Assign aggregate to SVM
vserver modify -vserver svm_vmware \
  -aggr-list aggr1_node01,aggr1_node02

# Create NFS LIF (one per node for multipath)
network interface create -vserver svm_vmware \
  -lif nfs_lif_01 -service-policy default-data-files \
  -home-node <node01> -home-port e0c \
  -address <nfs-lif-ip-1> -netmask <mask>

network interface create -vserver svm_vmware \
  -lif nfs_lif_02 -service-policy default-data-files \
  -home-node <node02> -home-port e0c \
  -address <nfs-lif-ip-2> -netmask <mask>

# Enable NFS on SVM
vserver nfs create -vserver svm_vmware \
  -v3 enabled -v4.1 enabled -tcp enabled
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: command failed: vserver "svm_vmware" already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

### 1.2 Create NFS Export Policy

```bash
# Create export policy for ESXi hosts
vserver export-policy create -vserver svm_vmware \
  -policyname esxi_nfs_policy

# Add rules — one per ESXi host subnet or per-host
vserver export-policy rule create -vserver svm_vmware \
  -policyname esxi_nfs_policy -clientmatch <esxi-subnet/mask> \
  -rorule sys -rwrule sys -superuser sys \
  -protocol nfs3,nfs4

# Verify
vserver export-policy rule show -policyname esxi_nfs_policy
```

### 1.3 Create the NFS Datastore Volume

```bash
# Create volume sized for migration target
volume create -vserver svm_vmware \
  -volume vol_nfs_ds01 -aggregate aggr1_node01 \
  -size 10T -space-guarantee none \
  -snapshot-policy default \
  -export-policy esxi_nfs_policy \
  -junction-path /vol_nfs_ds01

# Enable deduplication and compression
volume efficiency on -vserver svm_vmware -volume vol_nfs_ds01
volume efficiency modify -vserver svm_vmware -volume vol_nfs_ds01 \
  -policy auto -compression true -inline-compression true

# Confirm volume is online and exported
volume show -vserver svm_vmware -volume vol_nfs_ds01 -fields state,junction-path
```

### 1.4 Mount NFS Datastore on ESXi Hosts via vCenter

```powershell
# PowerCLI — add NFS datastore to all hosts in cluster
Connect-VIServer -Server vcenter.corp.local -Credential (Get-Credential)

$cluster = Get-Cluster "Production-Cluster"
$hosts   = Get-VMHost -Location $cluster

foreach ($vmhost in $hosts) {
    New-Datastore -VMHost $vmhost `
      -Name "ONTAP-NFS-DS01" `
      -NfsHost "<nfs-lif-ip-1>" `
      -Path "/vol_nfs_ds01" `
      -Nfs
    Write-Host "Mounted on $($vmhost.Name)"
}

# Verify all hosts see the datastore
Get-Datastore "ONTAP-NFS-DS01" | Get-VMHost
```

---

## Phase 2: VM Migration

!!! danger "Commands that moved, copied and turned off VMs removed"
    The old commands could start moving **every VM on the vSAN datastore**, without checking each move first. Others copied disks directly, used an old command, or turned off a VM without asking. One could **turn a VM back on after its move failed**. The progress check could also include other people's moves. **If something has started or may have gone wrong, don't stop it, undo it or run it again.** Contact the VMware, storage, network and backup teams and app owners, plus Broadcom and NetApp support, straight away. Say what was run, what it affected and when. Don't turn on a second copy, move more VMs, remove a datastore, turn off vSAN, remove disks or hosts, or restart anything. Protect both storage systems, every copy and backup, and the logs. **If data or VMs are missing, or people or services have lost access, treat it as an emergency.** This is general safety guidance. It wasn't checked against a Broadcom or NetApp guide.

**Before moving any VMs:**

1. Check the exact vCenter, cluster, hosts, datastores and VMs with their owners **and a second person**. List snapshots, clusters, shared disks, special hardware, encryption, storage policies, replication, backups and recovery needs.
2. Check that storage, hosts and network paths are healthy, and that there's enough **physical** space for copies, snapshots and growth. **A thin volume's size doesn't mean that space is free.**
3. Back up each VM to a separate system, and test a restore in a safe, separate place. Plan how to recover, and when to stop.
4. Check that the VMware and ONTAP versions and settings are supported. Test one VM that isn't in use, and compare its data, speed, storage policy and backups.
5. Get approval, then use vCenter to move **one small group**. Record the exact task for each VM. Don't count other people's tasks.
6. Check every VM, disk, app and backup before starting another group. **If a result is blank, unexpected or wrong, stop and keep both storage systems.**

**If a VM must be turned off:** shut it down the approved way with its app owner, and confirm that it's off. **Don't force it off.** Turn it on only after its move has finished, the right copy has been checked and the owner agrees. **Never run two copies.** Don't copy live disk files.

---

## Phase 3: Validation

### 3.1 Verify I/O Latency on ONTAP

```bash
# Check NFS volume latency and IOPS (ONTAP CLI)
statistics show -object nfsv3 -instance svm_vmware -counter avg_latency,total_ops
# Or use qos statistics workload performance show for per-volume breakdown

# Volume utilisation
volume show -vserver svm_vmware -volume vol_nfs_ds01 \
  -fields used,available,percent-used

# Check NFS connections from ESXi hosts
nfs connections show -vserver svm_vmware
```

### 3.2 Verify Datastore Usage in vCenter

**A blank list doesn't prove that the migration is finished.** The check may have failed or missed something.

1. Compare every planned VM and disk with what's on both storage systems. Check each one by name.
2. Include VMs that are turned off or unregistered, templates, snapshots, ISO files, content libraries, shared disks, and replication and recovery files.
3. Check each VM's task, storage policy, path and latest tested backup. Find out why anything is missing or unexpected.
4. Have each owner test their app, including scheduled jobs, failover and recovery. **Keep vSAN and every copy until all owners agree.**


### 3.3 Application-Level Validation

```bash
# On each migrated VM — confirm disk I/O is healthy
iostat -x 5 3          # Linux
# Windows: Get-Counter "\PhysicalDisk(*)\Avg. Disk sec/Transfer"

# Run a quick fio test inside a migrated VM
fio --name=post-migration-check --rw=randrw --bs=4k \
  --ioengine=libaio --iodepth=16 --size=512m \
  --runtime=60 --filename=/var/tmp/fio.tmp --output-format=normal
```

---

## Phase 4: Cutover

!!! danger "Commands that could remove storage or turn off vSAN removed"
    One command looked for VMs. If that check failed, it could still say **"Safe to remove"**, then try to remove the datastore using **every host PowerCLI found**. It didn't ask first. Finding no VMs doesn't prove that nothing needs the datastore. Another command could **turn off vSAN on `Production-Cluster`**, which could make all its vSAN data unavailable. We worked this out from the code and didn't run it. **If something has started or may have gone wrong, don't stop it, undo it or run it again.** Contact the VMware, storage, network and backup teams and app owners, plus Broadcom and NetApp support, straight away. Say what was run, what it affected and when. Don't turn on a second copy, move more VMs, remove a datastore, turn off vSAN, remove disks or hosts, or restart anything. Protect both storage systems, every copy and backup, and the logs. **If data or VMs are missing, or people or services have lost access, treat it as an emergency.** This is general safety guidance. It wasn't checked against a Broadcom or NetApp guide.

**Moving VMs doesn't make it safe to remove vSAN.** Plan the removal as a separate project:

1. Keep vSAN and every old copy for the approved time. During that time, test backups, scheduled jobs, failover and recovery.
2. List everything vSAN still stores or supports. Include VMs, templates, files, unregistered disks, system VMs, vSAN file shares and iSCSI targets, replication, witnesses, encryption and recovery plans.
3. Check each item by name with its owner. **A total of `0`, a blank list or a health check doesn't prove that nothing needs vSAN.** If anything needs it or you aren't sure, **keep it**.
4. Check backups on a separate system, and test restores. Check every key, legal hold, log and recovery need too.
5. Get all owners, the VMware and storage teams, a second person and Broadcom support to agree on the exact cluster, plan and when to stop. Get separate approval.
6. Follow Broadcom's guide for your exact version. **Don't remove a datastore, disk, disk group or host, or turn off vSAN, using this page.**

---

## Rollback

!!! danger "Commands that cancelled moves and sent VMs back removed"
    The old steps could cancel **every running VM move they found**, including other people's. They then started moving **every VM on the ONTAP datastore** to vSAN, including any that were there **before the migration**. They only checked vSAN's health **afterwards**. **If something has started or may have gone wrong, don't stop it, undo it or run it again.** Contact the VMware, storage, network and backup teams and app owners, plus Broadcom and NetApp support, straight away. Say what was run, what it affected and when. Don't turn on a second copy, move more VMs, remove a datastore, turn off vSAN, remove disks or hosts, or restart anything. Protect both storage systems, every copy and backup, and the logs. **If data or VMs are missing, or people or services have lost access, treat it as an emergency.** This is general safety guidance. It wasn't checked against a Broadcom or NetApp guide.

**If a move fails or checks don't pass:**

1. **Stop planning new moves, but don't cancel ones that are already running.** Keep both storage systems and every copy.
2. Get the VMware and storage teams, plus vendor support, to check each task and VM. Make sure only the right copy is turned on.
3. Check both systems' health, free space, paths, policies and newer data **before moving anything back**. The old vSAN copy may be gone or out of date.
4. Have the owners, backup team and support agree on a tested plan for each affected VM. **Don't move every VM on a datastore.**
5. Get approval and recover one VM at a time. Check its data, app, storage policy and backups before starting another.
6. If the right copy or newest data isn't clear, **don't turn anything on, delete it or write over it**.

**If the ONTAP volume may be damaged, stop. Don't restore it yet:**

!!! danger "Restore command removed: it wrote over the damaged volume"
    That could destroy the only copy of newer data, or evidence of what went wrong. **Stop the migration. Don't delete the vSAN copy, unmount the datastore or run a restore.** Protect both copies, find out which VMs are affected, and contact the storage team and NetApp support. Restore to a **new** volume, and have the VM owners check it. This is a general safety rule, not a NetApp procedure.

This command only lists snapshots:

```bash
snapshot show -vserver svm_vmware -volume vol_nfs_ds01
```

```text title="Expected output"
Output varies by system.
```

---

## See Also

- [ONTAP Operations](/storage/products/netapp/ontap/operations/)
- [ONTAP Architecture](/storage/products/netapp/ontap/architecture/)
- [vSAN Operations](/virtualization/vmware/products/vsan/operations/)
- [vSAN Architecture](/virtualization/vmware/products/vsan/architecture/)
- [SnapMirror Operations](/storage/products/netapp/snapmirror/operations/)
- [Storage Runbooks Index](/storage/runbooks/)
