---
tags:
  - architecture
  - vmware
  - vcenter
description: "Rules for vCenter inventories: names, HA and DRS settings, virtual hardware, disks and snapshots."
---
# vCenter — Standards

<div class="kb-summary">
Rules for clusters and virtual machines, so that all of them look and behave the same.

*Applies to: vCenter 9.x (VCF/VVF 9) and vCenter 8.0 U3 (support ends 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

n: "Clear names"
h: "HA: restart after a failure"
d: "DRS: balance the load"
v: "Same virtual hardware"
s: "Snapshots: short"
n -> h -> d -> v -> s
```

!!! note "These are suggestions"
    Your company's rules come first. Write down each exception, with an owner and an end date.

## Names

| Object | Pattern | Example |
|---|---|---|
| Datacenter | `DC-<site>` | `DC-LON` |
| Cluster | `CL-<site>-<use>` | `CL-LON-PROD` |
| Host | Full DNS name | `esx01.example.com` |
| Datastore | `DS-<type>-<array>-<nn>` | `DS-VMFS-PURE01-01` |
| Distributed switch | `VDS-<site>-<nn>` | `VDS-LON-01` |
| Port group | `PG-<vlan>-<use>` | `PG-200-VMOTION` |

Use [tags](../operations/procedures.md#managing-vsphere-tags) for things that change, such as the owner. Don't put them in the name.

## Cluster: HA

| Setting | Value | Why |
|---|---|---|
| vSphere HA | On | Restarts the machines when a host fails |
| Admission control | On, for 1 host failure | vCenter then works out the percentage from the number of hosts. **Don't type a fixed 25%:** that's only right for 4 hosts |
| Bigger clusters | 2 host failures | So that one can fail during maintenance |
| Heartbeat datastores | 2 | With only vSAN, HA has none. That's normal |
| VM monitoring | VMware Tools, if you want it | It restarts a frozen machine. Test it first |
| Restart priority | High for DNS, domain controllers and databases | Others need them |

## Cluster: DRS

| Setting | Value | Why |
|---|---|---|
| Automation | Fully automated | It also empties hosts for updates |
| Migration threshold | 3, the default | Good for most. 4 and 5 are for load that changes fast |
| Rules | Few | Keep two domain controllers apart. Too many rules stop DRS from working |

## Virtual Hardware

| Setting | Value |
|---|---|
| Network card | VMXNET3 |
| Disk controller | PVSCSI, or NVMe if the system supports it |
| Hardware version | The newest one that **all** your hosts support, including the ones for disaster recovery |
| Firmware | UEFI with Secure Boot |
| VMware Tools | Installed and current |
| Size | Start small. Too many CPUs make a machine slower, not faster |

**CPU hot add:** only turn it on if you'll use it. Up to vSphere 7, and with older hardware versions, it hides the real layout of processor and memory from big machines (NUMA), which costs speed. Hardware version 20 on vSphere 8 fixed that. See [KB 438023](https://knowledge.broadcom.com/external/article/438023).

## Disks

| Storage | Type |
|---|---|
| vSAN | Thin. The storage policy decides |
| NFS | The array decides, mostly thin |
| VMFS | Thin for most machines. *Eager zeroed thick* for shared disks of clusters, and for databases that write a lot |

After the first write to a block, thin disks are as fast as thick ones. But they can fill the datastore, so set an alert at 80%.

Keep the system and the data on separate disks. Then you can grow or restore them on their own.

## Snapshots

- A snapshot **isn't a backup**. It needs the original disk
- Delete it within 72 hours. Broadcom gives this limit in [KB 318825](https://knowledge.broadcom.com/external/article/318825)
- Use only 2 or 3 in a row
- For databases, and domain controllers, use the backup tool
- Give it a clear name and an end date

See [Take and remove a snapshot](../../../operations/runbooks/vm-snapshot.md).

## See also

- [vCenter — How It Works](how-it-works.md)
- [vCenter — Deploy](../deploy/index.md)
- [ESXi — Standards](../../esxi/architecture/design-standards.md)
