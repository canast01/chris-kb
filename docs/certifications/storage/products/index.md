---
tags:
  - certifications
description: "Storage products for the exams: Dell, NetApp and Everpure (Pure Storage) systems, what each one is for, and names that changed."
---
# Storage Products for the Exams

<div class="kb-summary">
Which product does what, for three vendors.

*Applies to: Storage certifications, checked on 2026-12-31*
</div>

## Block, file or object

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "What does the\napp ask for?"
b: "BLOCK\nPowerMax\nPowerStore\nASA\nFlashArray"
f: "FILE\nPowerScale\nAFF, FAS\nFlashBlade"
o: "OBJECT\nECS\nStorageGRID\nFlashBlade"
q -> b: "a disk"
q -> f: "a shared folder"
q -> o: "S3"
```

## Dell

| Product | For | Remember |
|---|---|---|
| PowerMax | The most important block data | Copies with **SRDF** |
| PowerStore | Block and file, medium size | Grows by adding appliances to a cluster |
| PowerScale | Very large file shares | **OneFS**: one file system over all nodes. Was Isilon |
| Unity XT | Block and file, medium size | Older line. New projects usually take PowerStore |
| ECS | Object storage | S3 |
| Data Domain | Backups | Strong deduplication |

**AppsON** (VMs that run on the array) was only for the PowerStore **X** models, not for all PowerStore systems.

## NetApp

| Product | For | Remember |
|---|---|---|
| AFF | Block and file on flash | Runs ONTAP |
| ASA | Only block, on flash | Runs ONTAP |
| FAS | Block and file, with hard disks | Runs ONTAP |
| Cloud Volumes ONTAP, ONTAP Select | ONTAP in the cloud, or as a VM | Same commands |
| StorageGRID | Object storage | Rules decide where data goes |

- **SnapMirror** copies data to another ONTAP system.
- **SnapVault** is today a kind of SnapMirror policy that keeps more snapshots at the target.
- **FabricPool** moves cold blocks to object storage.

## Everpure (was Pure Storage)

| Product | For |
|---|---|
| FlashArray//XL and //X | Fast block and file |
| FlashArray//C | Much space, lower price |
| FlashArray//E | Even more space, for data you use rarely |
| FlashBlade//S | Fast file and object |
| FlashBlade//E | Large file and object, lower price |
| FlashBlade//EXA | Very large AI and HPC systems |
| Portworx | Storage for Kubernetes |

- **ActiveCluster:** both sites write, nothing is lost if one fails.
- **ActiveDR:** the second site follows a moment later.
- **SafeMode:** nobody can delete the snapshots before their time, not even an admin.
- **Evergreen:** subscriptions with new controllers without moving data.

## Test yourself

- [ ] Name the replication of PowerMax and of ONTAP
- [ ] Say when to use FlashBlade and not FlashArray
- [ ] Say which NetApp line is only for block

Sources: [ONTAP family](https://docs.netapp.com/us-en/ontap-family/), [FabricPool](https://docs.netapp.com/us-en/ontap/fabricpool/index.html), [FlashArray](https://www.everpuredata.com/products/unified-block-file-storage.html), [FlashBlade](https://www.everpuredata.com/products/unstructured-data-storage.html).

## See also

- [Dell storage](../../../storage/products/dell/index.md)
- [NetApp](../../../storage/products/netapp/index.md)
- [Everpure](../../../storage/products/pure/index.md)
