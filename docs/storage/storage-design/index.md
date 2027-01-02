---
tags:
  - storage
  - architecture
description: "Storage design step by step: know the workload, choose the type of storage and the connection, work out the space, and protect the data."
---
# Storage Design

<div class="kb-summary">
Five questions to answer before you buy or build storage, with the numbers worked out.

*Applies to: Storage of any vendor*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Who uses it,\nand how?"
b: "2. Which type\nof storage?"
c: "3. Which\nconnection?"
e: "4. How much\nspace?"
f: "5. How is it\nprotected?"
a -> b -> c -> e -> f
```

## 1. Who Uses It, and How?

**Measure first.** Ask for the numbers of a busy day, not the average.

| Workload | Reads and writes | Needs most |
|---|---|---|
| Databases | many small ones, mixed | short waiting time |
| Virtual desktops | small, and all at once in the morning | power for the peak |
| File shares | mixed sizes | space |
| Backup | large, one after another | throughput |
| Archive | written once, rarely read | a low price |
| Reports, analytics | large reads | throughput |

**Virtual desktops:** in the morning, when everyone signs in, the load can be many times higher than at noon. Build for the morning.

## 2. Which Type of Storage?

| Type | Waiting time, roughly | Good for |
|---|---|---|
| NVMe flash | well under 1 ms | databases, most machines |
| SAS or SATA flash | under 1 ms | general use |
| Flash and disks mixed | 1 to 10 ms | test, file shares |
| Disks | 5 to 20 ms | backup |
| Object storage, tape | slow | archive |

These are rough numbers. Your vendor's sizing tool gives the real ones for your workload.

??? info "Where the Dell products fit"

    | Product | Good for |
    |---|---|
    | PowerMax | the most important databases, with SRDF to a second site |
    | PowerStore | most machines and databases, block and file |
    | Unity XT | older mixed systems. PowerStore is the usual next step |
    | PowerScale | very many files |
    | ECS / ObjectScale | object storage |
    | Data Domain | backup copies, saved without duplicates |

    Pages: [Storage products](../products/index.md).

## 3. Which Connection?

| Connection | Type | Choose it for |
|---|---|---|
| Fibre Channel | block | databases, when you have or want a separate network |
| iSCSI | block | block storage over normal Ethernet |
| NVMe over Fabrics | block | the shortest waiting time. Check that hosts and array both support it |
| NFS | files | VMware and Linux |
| SMB | files | Windows |
| S3 | objects | backup copies and archive |

**For all of them:**

- **Two separate ways** to the storage: two cards, two switches. One can fail, or be updated
- iSCSI and NFS get their **own VLAN**
- Large packets (MTU 9000) only if **every** device on the way has them. Test it: one device in between with 1500 causes strange hanging

More: [Fibre Channel design](../../san/index.md).

## 4. How Much Space?

`usable = raw × protection × (1 − what you keep free)`

| Protection | You can use |
|---|---|
| RAID 1 or 10 | 50% |
| RAID 5 (4+1) | 80% |
| RAID 6 (4+2) | 67% |
| RAID 6 (6+2) | 75% |

**Example, vSAN:** 6 hosts, 4 drives of 3.84 TB each, two copies of everything.

| Step | Space |
|---|---|
| Raw: 6 × 4 × 3.84 | 92 TB |
| Two copies: × 50% | 46 TB |
| Less 15% for snapshots and vSAN itself | 39 TB |
| Less 20% free space | **31 TB** |

So you can use about **one third** of what you buy. With RAID 5 it's about half.

- **Saving space** (compression, deduplication) depends on your data. Encrypted data and video hardly shrink. Ask the vendor for a guarantee in writing
- **Thin volumes** promise more space than there is. If the real space runs out, **writing stops for everyone**. Set a warning at 75% of the **real** space
- **Growth:** plan for 3 years, and remember how long an order takes

## 5. How Is It Protected?

Each layer helps against something else. You need several.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

a: "RAID:\na disk fails"
b: "Snapshots: someone\ndeletes a file"
c: "Replication:\nthe site is gone"
e: "Backup: attack, or\ndamage seen late"
f: "Locked backup copy:\nattack on the backup"
a -> b -> c -> e -> f: "not enough?"
```

- **Snapshots** are on the same storage. If the array is gone, they're gone
- **Synchronous replication** loses nothing, but needs a short distance. **Asynchronous** loses seconds to minutes, at any distance
- **Replication copies mistakes too.** It isn't a backup
- **3-2-1-1:** three copies, on two kinds of storage, one in another place, and one that **nobody can change**

| Data | Snapshots, as a start |
|---|---|
| Production | every 4 hours for 2 days, and daily for 7 days |
| Test | daily, for 3 days |

For SQL Server and Oracle, use snapshots that the database knows about. Otherwise the copy may not start cleanly.

## On Linux Servers

**Several paths to one disk** need `multipath`. It already knows the right settings for most arrays.

```bash
# Switch it on with the normal settings (Red Hat and similar)
mpathconf --enable --with_multipathd y
# Every disk should show all its paths as "active ready"
multipath -ll
```

!!! warning "Don't copy settings from another array"
    An older version of this page set all paths to *multibus*, which treats them as equal. Many arrays have better and worse paths, so that makes them slow. It also left out `sda` by name, but that name can change after a restart. Use your vendor's host guide.

**Mount by label or UUID,** never by a name like `/dev/sdb`. Those names change.

```bash
# Show labels and UUIDs. Only reading
lsblk -f
# After you changed /etc/fstab: check it BEFORE you restart
findmnt --verify
```

For network storage, add `_netdev` in `/etc/fstab`, so Linux waits for the network.

!!! danger "mkfs deletes everything on the disk"
    It says that there's already a file system? **Stop.** Never add `-f`. Check the size and serial number, and ask the owner.

## Names

A name should tell you whose it is: `host_app_use_number`, for example `wsql01_mssql_log_01`.

## Checklist

- [ ] Peak load measured, not guessed
- [ ] Usable space worked out, with growth for 3 years
- [ ] Two separate ways from every host, and one was switched off as a test
- [ ] Warnings at 75% full, and for slow answers
- [ ] Snapshots, replication and backup each have an owner
- [ ] One backup copy can't be changed
- [ ] **A restore was tested** before the system went live
- [ ] Versions checked in the vendor's support list

## See also

- [Storage products](../products/index.md)
- [VMware Platform Design Decisions](../../virtualization/vmware/reference/design-decisions/index.md)
- [Backup](../../backup/index.md)
