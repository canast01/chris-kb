---
tags:
  - internals
  - vmware
---
# vSphere Storage Architecture — Datastores, Policies, and Advanced Features

vSphere supports a broad set of storage protocols and datastore types. Choosing the right combination depends on performance requirements, existing hardware, budget, and operational complexity. This page covers the full vSphere storage stack from protocols through SPBM policies, multipathing, and advanced features such as NVMe-oF and PMem — all areas covered on the VCP-DCV 8 exam.

---

## Storage Protocol Overview

Your choice of protocol decides the cabling, the adapters and the datastore types you can use. **Real speed depends mostly on the array and the network**, so test with your own workload instead of relying on typical latency figures.

### Protocol Comparison Table

| Protocol | Runs over | Datastore type | Good for |
|---|---|---|---|
| Fibre Channel (FC) | Its own FC network (adapters and switches) | VMFS | Large sites that already have FC |
| iSCSI | Normal IP network | VMFS | Shared block storage without FC equipment |
| iSER | iSCSI over an RDMA network | VMFS | iSCSI with less CPU use. Needs RDMA adapters |
| NFS 3 or 4.1 | Normal IP network | NFS | File-based storage arrays |
| NVMe over Fabrics | FC, RDMA (RoCE v2) or TCP | VMFS | All-flash arrays that support NVMe |

vSAN isn't in this table because it uses the hosts' own drives.

> **VCP-DCV Exam Note:** iSCSI can use either a software initiator (built into ESXi VMkernel, no HBA required) or a hardware initiator (dedicated iSCSI HBA). Software iSCSI uses more CPU but is cheaper. Hardware iSCSI offloads processing to the HBA. Both support multipathing.

### FC vs iSCSI vs NFS Decision Guide

```text
Need shared block storage?
    ├── Already have FC fabric? → Use FC (VMFS)
    ├── IP-only network? → Use iSCSI (VMFS)
    └── Need file-level sharing or templates? → Use NFS

Need HCI / converged storage?
    └── Use vSAN (local drives pooled via software)

Already using vVols?
    └── Plan your move away (deprecated from version 9.0)
```

---

## Datastore Types

### VMFS 6

VMware's native clustered filesystem. Multiple ESXi hosts can mount the same VMFS6 volume simultaneously and access different files at the same time. Locks stop two hosts from changing the same file.

- Largest datastore: **64 TB**. The block size is always 1 MB
- Supports thin provisioning, snapshots, linked clones
- Requires block storage (FC, iSCSI, local SAS/NVMe)
- On-disk locking uses **ATS (Atomic Test and Set)** on hardware that supports it

**To create a datastore**, use the vSphere Client: right-click the host or cluster and choose **Storage → New Datastore → VMFS**. It shows you which disks are free, so it's safer than the command line.

```bash
# Read-only checks on an ESXi host

# Mounted datastores and their size
esxcli storage filesystem list

# Which disk each VMFS datastore is on
esxcli storage vmfs extent list

# Partitions already on each disk
esxcli storage core device partition list
```

```text title="What to look for"
The disk's naa ID in the second and third lists.
If it's there, something is already on that disk.
```

!!! danger "Never erase a disk because a tool says it's already in use"
    An existing VMFS partition usually means **the disk holds live data, maybe from another cluster**. Find the owner first. If the client shows it as a snapshot or copy of a datastore, read [VMFS datastore copies](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/working-with-datastores-in-vsphere-storage-environment/managing-vsphere-vmfs-datastores.html) before you choose anything.

### NFS 3 and NFS 4.1

| Feature | NFS 3 | NFS 4.1 |
|---|---|---|
| Sign-in | AUTH_SYS only | AUTH_SYS or Kerberos (krb5, krb5i) |
| Several paths to the server | No | Yes, with session trunking |
| Several connections (nConnect) | Yes. 4 per datastore by default, up to 8 | Yes |
| File locking | VMware's own locks | Locks on the server |
| Storage I/O Control | Yes | No |

**Never mount the same share as NFS 3 on one host and NFS 4.1 on another.** They lock files differently, so VMs can be corrupted.

Sources: [NFS concepts](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/working-with-datastores-in-vsphere-storage-environment/nfs-datastore-concepts-and-operations-in-vsphere-environment.html) and [NFS networking](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/working-with-datastores-in-vsphere-storage-environment/nfs-datastore-concepts-and-operations-in-vsphere-environment/guidelines-and-requirements-for-nfs-storage-with-esxi/nfs-networking.html).

> **VCP-DCV Exam Note:** Kerberos and multipathing need **NFS 4.1**.

### vSAN

Hyperconverged storage — local drives from each ESXi host are pooled into a distributed datastore. No external storage array needed. Covered extensively in the vSAN section of this KB; key points for storage comparison:

- Needs at least **3 hosts**, or 2 hosts plus a witness. This is the same for OSA and ESA. One more host than the minimum gives vSAN room to repair itself
- Storage policies (SPBM) define resilience per VM
- ESA **requires** NVMe drives

### vVols (Virtual Volumes)

!!! warning "vVols is being removed"
    Broadcom deprecated vVols in version 9.0 and will remove it later. In 8.x it only gets critical fixes. **Don't start new vVols projects**, and plan how to move existing ones. See [Broadcom KB 401070](https://knowledge.broadcom.com/external/article/401070/deprecation-of-vmware-vsphere-virtual-vo.html).

vVols moves storage management from the LUN/volume level to the per-VM level. The array creates a storage container; each VM's files (vmdk, config, swap) become individual objects on the array managed via VASA.

- Requires a VASA-capable storage array
- No datastore formatting on the host side — the array manages objects
- Storage policies (SPBM) drive provisioning directly on the array
- Enables per-VM snapshots and replication on the array itself

### Datastore Clusters and Storage DRS (SDRS)

A datastore cluster groups multiple datastores so that SDRS can balance space and I/O load across them, similar to how compute DRS balances hosts.

```text
Datastore Cluster: GOLD-STORAGE
  ├── Datastore: SAN-LUN-01  (10 TB, 80% full)
  ├── Datastore: SAN-LUN-02  (10 TB, 40% full)
  └── Datastore: SAN-LUN-03  (10 TB, 55% full)
        │
        SDRS migrates VMDKs via Storage vMotion
        to rebalance space and I/O
```

SDRS can suggest moves or make them itself.

**Balancing by I/O is deprecated from 8.0 Update 3.** It still works in versions 7 and 8. Balancing by **free space** isn't affected ([VMware announcement](https://blogs.vmware.com/cloud-foundation/2024/06/25/storage-drs-storage-io-control-deprecations/)).

---

## Storage Policies — SPBM

Storage Policy-Based Management (SPBM) is a framework that decouples storage capability requirements from specific arrays or datastores. You define a policy describing what you need; vCenter finds compliant storage and enforces the policy at provisioning time.

### How SPBM Works

1. You create a policy that describes what the VM needs.
2. You choose the policy when you create the VM or a disk.
3. vCenter shows which datastores match it.
4. You check compliance later to see whether it still matches.

### Policy Components

A storage policy consists of one or more rule sets. Each rule set specifies capabilities that the datastore must support:

| Component | Example |
|---|---|
| Capability namespace | `VSAN`, `DataServicePolicy`, array-specific |
| Rule: failures to tolerate | FTT=1 (vSAN: tolerate 1 failure) |
| Rule: RAID level | RAID-1 (mirroring) or RAID-5/6 (erasure coding) |
| Rule: IOPS limit | Maximum 5000 IOPS per VMDK |
| Rule: storage tier | All-flash required |

### Compliance States

| State | Meaning | What to do |
|---|---|---|
| Compliant | The datastore meets the policy | Nothing |
| Noncompliant | The datastore doesn't meet the policy right now | Fix the storage, or move the VM |
| Out of Date | The policy was changed but not applied again | Reapply the policy |
| Not Applicable | The policy asks for features this type of datastore doesn't have | Choose the right policy or datastore |
| Unknown | vCenter couldn't find out | Check the storage provider |

To check now, select the VM, open **Configure → Policies**, and choose **Check VM Storage Policy Compliance**.

Source: [Storage policies and VMs](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/storage-policy-based-management-in-vsphere/vsphere-storage-policies-and-virtual-machines.html).

> **VCP-DCV Exam Note:** After a vSAN host fails, a VM can become **Noncompliant** and still run. It's working, but with less protection than the policy asks for. **Out of Date** means someone edited the policy and didn't reapply it.

### Applying Policies

```text
vSphere Client:
  VM → Edit Settings → VM Storage Policy → [select policy]

PowerCLI:
  $policy = Get-SpbmStoragePolicy -Name "vSAN-RAID5-FTT1"
  $vm = Get-VM "PROD-DB01"
  Get-SpbmEntityConfiguration -VM $vm, (Get-HardDisk -VM $vm)     # check first
  Set-SpbmEntityConfiguration -StoragePolicy $policy -Configuration `
    (Get-SpbmEntityConfiguration -VM $vm, (Get-HardDisk -VM $vm))

On vSAN, a new policy can copy a lot of data. Check free space, and don't
change many VMs at once.
```

---

## VAAI and VASA

### VAAI — vStorage APIs for Array Integration

VAAI offloads specific storage operations from the ESXi host CPU to the storage array. This reduces host CPU overhead and significantly improves performance for bulk operations.

**VAAI Block (FC/iSCSI) primitives:**

| Primitive | What it does | Benefit |
|---|---|---|
| Full Copy (also called XCOPY or Clone Blocks) | Copies data inside the array instead of through the host | Faster cloning and Storage vMotion |
| Write Same (Zero Out) | Fills a range of blocks with zeros on the array | Fast VMFS creation and eager-zeroed thick provisioning |
| ATS (Atomic Test and Set) | Hardware-accelerated VMFS locking | Replaces SCSI reservations; much lower latency |
| UNMAP (space reclaim) | Tells the array which blocks are no longer used | Gives free space back on thin-provisioned LUNs |

**VAAI NAS primitives:**

| Primitive | What it does |
|---|---|
| Full File Clone | Array-side clone of VM files (no data over network) |
| Reserve Space | Reserve space for thick-provisioned files on NAS |
| Extended Statistics | Report space usage accurately to ESXi |

> **VCP-DCV Exam Note:** VAAI requires both ESXi support AND array firmware support. If the array does not support a primitive, ESXi falls back to the software path automatically. Know these names: **ATS, Full Copy (XCOPY), Write Same and UNMAP**. Full Copy and XCOPY are the same thing. Source: [Broadcom KB 318941](https://knowledge.broadcom.com/external/article/318941/frequently-asked-questions-for-vstorage.html).

### VASA — vStorage APIs for Storage Awareness

VASA is the mechanism by which storage arrays advertise their capabilities to vCenter. Without VASA, vCenter cannot know what features (replication, dedup, tiers) a datastore supports, and SPBM cannot match policies to arrays.

For vVols, VASA is mandatory — the VASA provider on the array handles all object creation and management for vVol-based VMs.

---

## Multipathing

ESXi uses one of two built-in plug-ins to manage the paths to a storage device:

- **NMP (Native Multipathing Plug-in)** for most SCSI devices, including FC and iSCSI.
- **HPP (High-Performance Plug-in)** for NVMe over Fabrics and other fast devices. It has its own path choices, and round robin is the default ([details](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/understanding-multipathing-and-failover-in-the-esxi-environment/vmware-hpp.html)).

### NMP Architecture

```text
VM I/O Request
      │
      ▼
  NMP (Native Multipathing Plugin)
      │
      ├── SATP (Storage Array Type Plugin)
      │     Identifies array vendor, manages path health
      │     Examples: VMW_SATP_ALUA, VMW_SATP_SVC, VMW_SATP_LOCAL
      │
      └── PSP (Path Selection Plugin)
            Selects which physical path to use for each I/O
            Examples: VMW_PSP_RR, VMW_PSP_MRU, VMW_PSP_FIXED
```

### Path Selection Plugins (PSP)

| Policy | What it does | Default for |
|---|---|---|
| Round Robin (`VMW_PSP_RR`) | Rotates I/O through the active paths | Many modern arrays |
| Most Recently Used (`VMW_PSP_MRU`) | Stays on one path until it fails, and doesn't move back by itself | Most active-passive arrays |
| Fixed (`VMW_PSP_FIXED`) | Uses the preferred path, and goes back to it when it recovers | Most active-active arrays without their own rule |

**Follow your array maker's guide.** It says which policy to use and whether other settings must change.

Source: [VMware path selection plug-ins](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage-8-0/understanding-multipathing-and-failover-in-the-esxi-environment/vmware-psps.html).

> **VCP-DCV Exam Note:** Round Robin works with active-active **and** active-passive arrays, because it only uses active paths. **Don't use Fixed on an active-passive array.** It can make the array keep switching controllers.

### iSCSI Multipath Setup

**Use port binding only when all the iSCSI VMkernel ports and the array are in the same subnet.** If your array uses a separate subnet for each path, don't bind the ports.

Before you bind:

- Each VMkernel port must have **one active** physical adapter. Set the others to **Unused**, not Standby.
- Don't use LACP or any other link grouping for these adapters.

```bash
# Find the software iSCSI adapter's name, such as vmhba65
esxcli iscsi adapter list

# Bind two VMkernel ports to it
esxcli iscsi networkportal add --adapter vmhba65 --nic vmk1
esxcli iscsi networkportal add --adapter vmhba65 --nic vmk2

# Check the binding, then look for new paths
esxcli iscsi networkportal list --adapter vmhba65
esxcli storage core adapter rescan --adapter vmhba65
esxcli storage core path list | grep -E "Runtime Name|State:"
```

```text title="What to look for"
Both VMkernel ports in the binding list.
More than one path to each LUN, and each path's state is "active".
```

Sources: [Broadcom KB 317719](https://knowledge.broadcom.com/external/article/317719/considerations-for-using-software-iscsi.html) and [KB 323116](https://knowledge.broadcom.com/external/article/323116/configuring-iscsi-port-binding-with-mult.html).

ALUA (Asymmetric Logical Unit Access) arrays expose preferred/non-preferred path states. ESXi selects paths accordingly via the SATP.

---

## SIOC — Storage I/O Control

SIOC stops one busy VM from slowing down the others on a shared datastore. When the datastore gets too slow, each VM disk gets a share of the I/O based on its **shares**.

!!! warning "Deprecated from vSphere 8.0 Update 3"
    Turning SIOC on for a datastore, and using shares and reservations in SIOC storage policies, are deprecated. They still work in versions 7 and 8 but will be removed later. **IOPS limits in storage policies stay.** See the [VMware announcement](https://blogs.vmware.com/cloud-foundation/2024/06/25/storage-drs-storage-io-control-deprecations/).

| Shares | Value |
|---|---|
| Low | 500 |
| Normal (default) | 1,000 |
| High | 2,000 |

- **Shares only matter while the datastore is congested.** The rest of the time, VMs use what they need.
- **An IOPS limit always applies**, even when the datastore is idle.
- **When it starts:** by default, SIOC works out the latency the datastore has at 90% of its peak throughput. You can set a fixed value from 5 to 100 ms instead. The reset value is 30 ms.
- **Where it works:** FC, iSCSI and NFS 3 datastores. It doesn't work with NFS 4.1 or RDMs.
- All hosts using the datastore must be in the same vCenter.

**To check or change it:** select the datastore, open **Configure → General**, and choose **Edit** next to **Datastore Capabilities**.

Source: [Manage storage I/O resources](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-resource-management/managing-storage-i-o-resources.html).

> **VCP-DCV Exam Note:** Shares work **only during congestion**. Limits work **all the time**. Remember 30 ms, but also know that the automatic setting is based on **90% of peak throughput**.

---

## Raw Device Mapping (RDM)

An RDM is a special VMFS file that acts as a proxy, pointing to a raw LUN on the storage array. The VM accesses the LUN directly rather than through a VMDK file.

### RDM Compatibility Modes

| | Virtual mode (vRDM) | Physical mode (pRDM) |
|---|---|---|
| What the VM sees | A normal virtual disk | The real LUN. Almost all SCSI commands go straight to it |
| VM snapshots | Yes | **No** |
| vMotion | Yes | Yes |
| Clone or make a template | Yes. The data is copied into a virtual disk | **No** |
| Storage vMotion | Moves the pointer file, or converts it to a virtual disk | Moves the pointer file only |
| Main use | Rarely needed now | Windows failover clusters across hosts, and SAN management tools |

**Do you still need an RDM?** Often not. Windows Server Failover Clustering can also use shared VMDKs on vSAN, or clustered VMDKs on FC or NVMe storage. Check [Broadcom KB 313472](https://knowledge.broadcom.com/external/article/313472) for the supported choices.

### RDM Requirements

- You must map a **whole LUN**, not a partition.
- The LUN can already hold data. That's how you attach an existing disk to a VM.
- **Every host that may run the VM must see the LUN**, with the same LUN ID.
- Don't create a VMFS datastore on a LUN that's used as an RDM. **It would destroy the VM's data.**

```powershell
# List every RDM in vCenter
Get-VM | Get-HardDisk -DiskType RawPhysical, RawVirtual |
  Select-Object Parent, Name, DiskType, ScsiCanonicalName, CapacityGB
```

Sources: [RDM limitations](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/raw-device-mapping-in-vsphere/introduction-to-raw-device-mapping-in-vsphere/limitations-of-raw-device-mapping.html) and [creating VMs with RDMs](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/raw-device-mapping-in-vsphere/create-vsphere-virtual-machines-with-rdms.html).

> **VCP-DCV Exam Note:** **Physical RDMs don't support VM snapshots or cloning, but they do support vMotion.** Backup tools that use VM snapshots can't back them up, so use a backup agent inside the guest.

---

## Advanced Storage: PMem, NVMe, and NVMe-oF

### Persistent Memory (PMem) as Datastore

NVDIMMs (Persistent Memory DIMMs) installed in ESXi hosts can be used as an ultra-low-latency storage tier:

- **vPMem** — the VM sees a virtual memory module (NVDIMM). The guest operating system must support it, and the VM needs hardware version 14 or later
- **vPMemDisk** — the VM sees a normal SCSI disk that is stored in persistent memory, so older guests can use it
- PMem datastore appears as a local datastore per host; not shared across hosts

Use cases: in-memory databases (Redis, SAP HANA), latency-critical transaction logs.

### NVMe Local Storage

ESXi supports NVMe drives directly (no SCSI emulation layer):
- NVMe namespaces appear as storage devices in ESXi
- VMFS6 can be created on NVMe devices
- Lower I/O overhead vs SCSI-attached SSDs
- vSAN ESA is designed around NVMe-only storage (no HDD or SATA SSD)

```bash
# NVMe adapters, controllers and namespaces on this host
esxcli nvme adapter list
esxcli nvme controller list
esxcli nvme namespace list
```

```text title="What to look for"
Every drive or array connection you expect. A namespace is the NVMe name for a disk.
```

### NVMe-oF — NVMe over Fabrics

NVMe-oF extends NVMe semantics over a network fabric, enabling shared NVMe storage with near-local latency:

| Transport | Notes |
|---|---|
| NVMe/FC | NVMe over Fibre Channel. Needs adapters, switches and an array that support it |
| NVMe/RDMA | ESXi uses RoCE v2. Needs RDMA adapters and a **lossless** Ethernet network |
| NVMe/TCP | Uses a normal IP network, but the adapter must still be on the compatibility list |

NVMe/FC and NVMe/RDMA arrived in ESXi 7.0, and NVMe/TCP in 7.0 Update 3. See the [requirements](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/about-vmware-nvme-storage/requirements-for-vmware-nvme-storage.html), and check your adapter and array in the [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/).

> **VCP-DCV Exam Note:** NVMe/TCP is the simplest to set up because it uses a normal IP network. NVMe also handles many more requests at once than SCSI, because it has many queues.

---

## Quick Reference — Key Facts for VCP-DCV

| Topic | Key fact |
|---|---|
| VMFS maximum datastore size | 64 TB |
| VAAI block primitives | ATS, Full Copy (XCOPY), Write Same, UNMAP |
| SIOC threshold | Set automatically at 90% of peak throughput. The reset value is 30 ms |
| Policy was edited but not reapplied | Out of Date |
| NFS version supporting Kerberos | NFS 4.1 only |
| Physical RDM | vMotion yes, snapshots and cloning no |
| Virtual RDM | vMotion, snapshots and cloning yes |
| vVols | Needs a VASA provider. Deprecated from 9.0 |
| Path policy | Follow the array maker. Round Robin suits most modern arrays |
| Path policy to avoid on active-passive arrays | Fixed |
| NVMe/TCP transport | Standard TCP/IP — no special fabric needed |
| PMem datastore scope | Per-host local only (not shared) |
