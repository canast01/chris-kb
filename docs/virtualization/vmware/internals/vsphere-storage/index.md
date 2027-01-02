---
tags:
  - internals
  - vmware
search:
  boost: 1.5
description: "Choose storage for vSphere: protocols, datastore types, storage policies, paths, RDM, NVMe, and what is going away."
---
# vSphere Storage

<div class="kb-summary">
Which storage to choose, how the paths work, and what Broadcom is removing.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "What do you have?" {shape: diamond}
f: "Fibre Channel:\nVMFS"
i: "Only IP network:\niSCSI with VMFS,\nor NFS"
v: "Disks in the hosts:\nvSAN"
q -> f
q -> i
q -> v
```

## Going Away

Don't start anything new with these:

| Feature | Status |
|---|---|
| **vVols** | Deprecated in 9.0, and will be removed ([KB 401070](https://knowledge.broadcom.com/external/article/401070)) |
| **Storage I/O Control** (SIOC) with shares | Works in 7 and 8. **Removed in 9.0.** IOPS **limits** in policies stay |
| **Storage DRS** balancing by speed | Works in 7 and 8. **Removed in 9.0.** Balancing by **free space** stays |

Sources: [VMware](https://blogs.vmware.com/cloud-foundation/2024/06/25/storage-drs-storage-io-control-deprecations/) and the [notes for version 9.0](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/release-notes/vmware-cloud-foundation-90-release-notes/platform-product-support-notes/product-support-notes-vsphere.html).

## Protocols

| Protocol | Network | Datastore | Good for |
|---|---|---|---|
| Fibre Channel | Its own | VMFS | Large sites that have it |
| iSCSI | IP | VMFS | Block storage without FC |
| iSER | IP with RDMA | VMFS | iSCSI with less CPU |
| NFS 3, 4.1 | IP | NFS | File storage |
| NVMe over Fabrics | FC, RDMA or TCP | VMFS | Fast all-flash arrays |

The speed depends mostly on the array and the network. Test with your own machines.

## Datastores

**VMFS 6:** up to 64 TB. All hosts can use it at the same time. Create it in the vSphere Client, because it shows which disks are free.

!!! danger "A disk that's \"in use\" is not free"
    An old VMFS partition usually means live data, maybe from another cluster. Find the owner first. Never erase it just because a tool complains.

```bash
# Only reading: datastores, their disks, and partitions
esxcli storage filesystem list
esxcli storage vmfs extent list
esxcli storage core device partition list
```

**NFS:**

| | NFS 3 | NFS 4.1 |
|---|---|---|
| Kerberos | No | Yes |
| Several paths | No | Yes |
| Several connections | 4 by default, up to 8 | Yes |
| Storage I/O Control (only version 7 and 8) | Yes | No |

**Use the same version on all hosts.** The locks are different, and mixing them can destroy machines.

**vSAN:** at least 3 hosts, or 2 and a witness. Better one more, for repairs. ESA needs NVMe disks. See [vSAN](../../products/vsan/index.md).

**Datastore cluster:** several datastores as one. Storage DRS moves disks when one gets full.

## Storage Policies

A policy says what a machine needs, such as *survive one failure*. vCenter shows which datastores fit.

| State | Meaning | Do this |
|---|---|---|
| Compliant | All good | Nothing |
| **Noncompliant** | The storage doesn't fit right now. The machine may still run, but less protected | Repair the storage, or move it |
| **Out of Date** | Someone changed the policy | Apply it again |
| Not Applicable | The datastore doesn't know this feature | Choose another policy |
| Unknown | No answer | Check the storage provider |

Check: machine → **Configure → Policies → Check VM Storage Policy Compliance**.

??? info "PowerCLI: change the policy of a machine"

    On vSAN, this can copy a lot of data. Check the free space, and don't change many machines at once.

    ```powershell
    $vm = Get-VM "PROD-DB01"
    $c  = Get-SpbmEntityConfiguration -VM $vm, (Get-HardDisk -VM $vm)
    $c   # look first
    Set-SpbmEntityConfiguration -StoragePolicy (Get-SpbmStoragePolicy -Name "vSAN-RAID5-FTT1") -Configuration $c
    ```

## Paths to the Storage

More than one path to each disk keeps machines running when a cable or switch fails.

| Policy | What it does | Typical for |
|---|---|---|
| **Round Robin** | Uses all active paths in turn | Most modern arrays |
| **Most Recently Used** | Stays on a path until it fails. Doesn't go back | Active-passive arrays |
| **Fixed** | Goes back to the preferred path | Older active-active arrays |

**Follow the guide of your array maker.** Never use *Fixed* with an active-passive array, because it can switch controllers all the time. NVMe uses its own plug-in (HPP), with Round Robin.

```bash
# More than one path for each disk, and all "active"?
esxcli storage core path list | grep -E "Runtime Name|State:"
```

### iSCSI with Two Ports

**Bind ports only when all of them and the array are in the same subnet.** One subnet for each path? Then don't bind ([KB 317719](https://knowledge.broadcom.com/external/article/317719)).

??? info "Bind two ports to the iSCSI adapter"

    Each port needs **one** active network card. Set the others to *Unused*, and not *Standby*. No LACP.

    ```bash
    # The names are examples
    esxcli iscsi adapter list
    esxcli iscsi networkportal add --adapter vmhba65 --nic vmk1
    esxcli iscsi networkportal add --adapter vmhba65 --nic vmk2
    esxcli iscsi networkportal list --adapter vmhba65
    esxcli storage core adapter rescan --adapter vmhba65
    ```

## The Array Helps: VAAI

The array does heavy work itself, and not the host. ESXi uses it automatically if the array can do it.

| Name | What it does |
|---|---|
| **ATS** | Locks small parts of a datastore, and not the whole disk |
| **Full Copy** (XCOPY) | Copies inside the array. Fast clones |
| **Write Same** | Writes zeros |
| **UNMAP** | Gives free space back to the array |

On NFS: Full File Clone, Reserve Space and Extended Statistics. **VASA** is different: with it, the array tells vCenter what it can do, for storage policies.

## A Whole LUN for One Machine: RDM

Often you don't need it any more. Windows clusters can also use shared disks on vSAN or clustered VMDKs ([KB 313472](https://knowledge.broadcom.com/external/article/313472)).

| | Virtual mode | Physical mode |
|---|---|---|
| Snapshots | Yes | **No** |
| vMotion | Yes | Yes |
| Clone, template | Yes, as a normal disk | **No** |
| For | Rarely | Windows clusters, SAN tools |

- Every host that may run the machine must see the LUN, with the same number
- **Never make a datastore on this LUN.** It destroys the data
- With physical mode, backup needs an agent in the guest

??? info "PowerCLI: find all RDMs"

    ```powershell
    Get-VM | Get-HardDisk -DiskType RawPhysical, RawVirtual |
      Select-Object Parent, Name, DiskType, ScsiCanonicalName, CapacityGB
    ```

## NVMe

| Over | Needs |
|---|---|
| Fibre Channel | Cards, switches and array that can do it |
| RDMA (RoCE v2) | RDMA cards, and a network **without loss** |
| TCP | A normal IP network, and a card on the compatibility list. Since 7.0 U3 |

```bash
esxcli nvme adapter list
esxcli nvme controller list
esxcli nvme namespace list
```

**Persistent memory** in a host is very fast storage, but only for this one host. **vPMem** shows it to the guest as memory (hardware version 14 or later), **vPMemDisk** as a normal disk.

??? info "Storage I/O Control (SIOC), for version 7 and 8"

    It shares a slow datastore fairly between machines. Low is 500 shares, normal 1,000, high 2,000.

    - Shares only count while the datastore is **too slow**. An IOPS **limit** counts always
    - It starts at the delay that the datastore has at 90% of its best speed. Or set 5 to 100 ms yourself
    - It works with FC, iSCSI and NFS 3, but not with NFS 4.1 or RDM
    - Datastore → **Configure → General → Datastore Capabilities → Edit**

## For the Exam

| Question | Answer |
|---|---|
| Largest VMFS datastore | 64 TB |
| Kerberos and several paths with NFS | Only 4.1 |
| Policy changed, but not applied | Out of Date |
| Physical RDM | vMotion yes. Snapshots and clones no |
| Software iSCSI or a card? | Software costs more CPU, a card costs more money |
| When do shares count? | Only when the datastore is too slow. Default: 90% of the best speed, reset value 30 ms |
| Easiest NVMe over a network | TCP |

## See also

- [vSphere Resource Management](../vsphere-resource-management/index.md)
- [vSphere Monitoring](../vsphere-monitoring/index.md)
- [vSAN](../../products/vsan/index.md)
