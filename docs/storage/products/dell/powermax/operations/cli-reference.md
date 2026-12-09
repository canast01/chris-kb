---
tags:
  - dell
  - operations
description: "Dell PowerMax SYMCLI reference from Dell's Solutions Enabler 10.x guides: discovery, SRPs, storage groups, devices, masking, SnapVX, SRDF, events and audit."
---
# PowerMax — CLI Reference (SYMCLI)

<div class="kb-summary">
SYMCLI (Solutions Enabler) commands for Dell PowerMax, taken from the examples in Dell's Solutions Enabler 10.x CLI user guides: discovery, array and director information, storage resource pools, storage groups, devices, masking views, SnapVX, SRDF, events and audit. Read-only commands unless marked.

*Applies to: PowerMax 2500 / 8500*
</div>

![PowerMax — CLI Reference (SYMCLI)](../../../../../assets/storage-dell-powermax-operations-cli-reference.svg)

## Before you begin

<!-- b1-pm2 -->
Every command on this page appears in Dell's **Solutions Enabler 10.5 Array Controls and Management CLI User Guide**,
the **SE 10.0 TimeFinder SnapVX CLI User Guide** or the **SE 10.4 SRDF Family CLI User Guide**. Nothing was run on a
real array. Replace `<SymmID>` with your array's ID (from `symcfg list`).

- Solutions Enabler installed on a management host that can see the array (gatekeepers or a client/server setup)
- Commands that **change** the array are marked; use them only in an approved change, following
  [Procedures](procedures.md#before-any-powermax-change)

## Discovery and Array Information

```text
symcfg discover
symcfg list
symcfg list -dir all -sid <SymmID>
symcfg list -dir all -port -sid <SymmID>
syminq
```

`symcfg discover` rescans the host for arrays and rebuilds the local Solutions Enabler database; it doesn't change the
array. `syminq` lists the devices the host can see.

## Storage Resource Pools and Service Levels

```text
symcfg -sid <SymmID> list -srp -v
symcfg -sid <SymmID> list -srp -detail
symcfg list -srp -demand -type sg -sid <SymmID>
symcfg -sid <SymmID> list -sl -detail -all
```

## Storage Groups

```text
symsg list -sid <SymmID>
symsg show <SgName> -sid <SymmID>
symsg -sid <SymmID> list -detail
```

Adding a device to a group changes the array: `symsg -sid <SymmID> -sg <SgName> add dev <dev>` (example in the guide).

## Devices

```text
symdev list -sid <SymmID>
symdev show <dev> -sid <SymmID>
symdev list -inventory -sid <SymmID>
```

## Masking Views and Access

```text
symaccess -sid <SymmID> list view
symaccess -sid <SymmID> show view <ViewName> -detail
symaccess -sid <SymmID> list -type storage -v
symaccess -sid <SymmID> list no_assignments
```

## Disks

```text
symdisk list -dskgrp_summary -sid <SymmID>
symdisk list -external -state -sid <SymmID>
```

## SnapVX

```text
symsnapvx -sid <SymmID> list
symsnapvx -sid <SymmID> -sg <SgName> -snapshot_name <SnapshotName> list -detail
```

Creating, linking and terminating snapshots change the array; see [Procedures](procedures.md) and the SnapVX guide.

## SRDF

```text
symrdf list -sid <SymmID>
symrdf -g <DgName> query
```

SRDF control actions (`failover`, `split`, `establish` and others) can overwrite the newest data. Follow the
[SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and the SRDF guide.

## Events and Audit

```text
symevent list -sid <SymmID> -start 12:00 -end 15:00 -v
symevent monitor -sid <SymmID> -i 15 -c 50 -warn
symaudit list -sid <SymmID> -start_date 01/02/2026:12:00:00 -end_date 01/02/2026:12:15:00 -v
symaudit list -text -sid <SymmID> -function_class Security
symaudit show -sid <SymmID>
```

## Performance

The Solutions Enabler guides we checked don't document a performance-statistics command, so none is listed here. Use
Unisphere for PowerMax's performance dashboards.

## Verify

- `symcfg list` shows the array with the expected ID
- Commands you ran match your Solutions Enabler version's guide

---

## See also

- [Powermax — Procedures](../procedures/)
- [Powermax — Scripts](../scripts/)
- [Powermax — Health Checks](../health-checks/)
