---
tags:
  - vmware
  - vsan
  - netapp
  - ontap
  - nfs
  - storage-migration
  - runbook
description: "Move VMs from vSAN to a NetApp ONTAP NFS datastore, step by step: prepare ONTAP, mount it, move small groups, check, and keep vSAN until all is proven."
---
# Move VMs from vSAN to ONTAP

<div class="kb-summary">
Move VMs from vSAN to a NetApp NFS datastore while they run. Small groups, and vSAN stays until everything is proven.

*Applies to: ONTAP 9.18.1–9.20.1 · vSphere 8.0 U3 and 9.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Check and back up"
b: "2. Prepare ONTAP"
c: "3. Mount on all hosts"
e: "4. Move ONE test VM"
g: "5. Move small groups"
h: "6. Keep vSAN.\nCheck for weeks"
a -> b -> c -> e -> g -> h
```
## Before you begin

- **Versions:** do vSphere, ONTAP and the network cards fit together? Look in NetApp's [Interoperability Matrix](https://mysupport.netapp.com/matrix/)
- **vSAN:** Skyline Health is green, and no resync runs
- **Backup:** every VM has one on **another** system, and you have tested a restore
- **Space:** look at the free space of the local tier on ONTAP, not only at the size of the volume
- **Testing:** the steps follow NetApp's and Broadcom's guides, but **weren't run on real systems**

**Write down for each VM:** owner, disks, snapshots, storage policy, backup job, replication. Look for these special cases:

| Case | Why it matters |
|---|---|
| Disks shared between VMs (clusters) | often can't move while they run. Ask the owner for a time window |
| vSAN encryption | it stays on vSAN. Plan encryption on ONTAP **before** you move |
| Old snapshots | get rid of them first, with the owner's OK |
| Site Recovery Manager, vSphere Replication | the protection has to be set up again |

## 1. Prepare ONTAP

**The easy way, and NetApp's first advice:** [ONTAP tools for VMware vSphere](https://docs.netapp.com/us-en/ontap-tools-vmware-vsphere-10/configure/create-datastore.html). In the vSphere Client it creates the volume and the access rules, and mounts the datastore on all hosts. Then go on with step 3.

**By hand:** the storage VM and **one address on each node** come first, as in [Create a Storage VM](../products/netapp/ontap/operations/procedures.md#create-a-storage-vm-and-an-address). Then:

```bash
vserver nfs create -vserver svm_vmware -v3 enabled -v4.1 enabled
# Rule for the datastores. The addresses are the storage vmkernel addresses of ALL hosts
vserver export-policy create -vserver svm_vmware -policyname esxi_ds
vserver export-policy rule create -vserver svm_vmware -policyname esxi_ds -clientmatch 192.0.2.21,192.0.2.22 -protocol nfs -rorule sys -rwrule sys -superuser sys
# Rule for the root volume: only reading
vserver export-policy create -vserver svm_vmware -policyname esxi_root
vserver export-policy rule create -vserver svm_vmware -policyname esxi_root -clientmatch 192.0.2.21,192.0.2.22 -protocol nfs -rorule sys -rwrule never -superuser sys
volume modify -vserver svm_vmware -volume svm_vmware_root -policy esxi_root
# The datastore
volume create -vserver svm_vmware -volume ds01 -aggregate aggr1_node1 -size 10TB -space-guarantee none -snapshot-policy none -security-style unix -policy esxi_ds -junction-path /ds01
# Test before you mount: may this host write?
vserver export-policy check-access -vserver svm_vmware -volume ds01 -client-ip 192.0.2.21 -authentication-method sys -protocol nfs3 -access-type read-write
```

- **The root volume needs a rule too.** Without it, mounting fails. Older versions of this page didn't say that
- **`-superuser sys`:** ESXi needs it, or VMs don't start
- **`-space-guarantee none`:** the 10 TB aren't reserved. Watch the local tier
- **`-snapshot-policy none`:** while you move VMs, snapshots fill up fast. Switch on your normal policy afterwards

Source: [NetApp, NFS for vSphere](https://docs.netapp.com/us-en/ontap-apps-dbs/vmware/vmware-vsphere-datastores-nfs.html).

## 2. Mount It on All Hosts

1. vSphere Client: right-click the cluster → **Storage → New Datastore → NFS**
2. Choose version 3 **or** 4.1. Write it down

!!! danger "The same NFS version on every host"
    Version 3 and 4.1 lock files in different ways. One datastore with both can **damage VMs**. Also use the same address and the same path on each host.

3. Enter the address, `/ds01`, and a name. Choose **all** hosts
4. Check on two hosts that large packets get through, if you use MTU 9000:

```bash
vmkping -I <storage-vmk> -d -s 8972 <nfs-address>
```

## 3. Move One Test VM

1. Right-click a VM that nobody needs → **Migrate → Change storage only**
2. Choose the new datastore, and a storage policy that fits it. **A vSAN policy doesn't fit**
3. Wait until the task has finished. Start the VM's program, and measure
4. Run a backup of it from the new place, **and restore it**

Something is wrong? Stop here. Nothing else has moved.

## 4. Move Small Groups

- Start with 3 to 5 VMs that aren't important. Then larger groups
- After each group: VM runs, program works, backup works, and there is enough space on ONTAP
- Look at the speed on ONTAP while it runs:

```bash
qos statistics volume latency show -vserver svm_vmware -volume ds01 -iterations 5
volume show -vserver svm_vmware -volume ds01 -fields size,used,percent-used
storage aggregate show -fields percent-used
```

**A move failed?** The VM keeps running from vSAN. Read the task's error first. Don't copy files by hand, don't switch the VM off by force, and never run two copies.

## 5. Keep vSAN for Now

!!! danger "An empty VM list doesn't mean that vSAN is empty"
    Don't delete the vSAN datastore, and don't switch vSAN off with this page. That's its own project, with its own approval.

Go through this list, name by name:

- VMs that are switched off, or not registered
- Templates, ISO files, content libraries
- vSAN file shares and iSCSI targets
- Scratch, logs and crash dumps of the hosts
- Replicas and recovery plans

Then wait for the time you agreed on, with at least one month end. Every owner has to say yes.

## If You Must Go Back

Move **one** VM at a time back to vSAN with *Change storage only*, as long as vSAN is healthy and has space. **Never move "everything on this datastore".** Other VMs may have been there before.

**Is the ONTAP volume damaged?** Don't restore over it. Call NetApp first, and keep both copies.

??? info "Do you have a saved copy of the old page?"

    Don't use its commands. Some of them moved **all** VMs without asking, cancelled moves of other people, switched a VM on again after a failed move, or removed the datastore when a check had failed.

## See also

- [ONTAP — Common Issues](../products/netapp/ontap/troubleshooting/common-issues.md)
- [vSAN — Procedures](../../virtualization/vmware/products/vsan/operations/procedures.md)
- [Storage Runbooks](index.md)
