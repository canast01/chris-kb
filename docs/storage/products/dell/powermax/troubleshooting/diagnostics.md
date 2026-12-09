---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Dell PowerMax diagnostics: read-only SYMCLI checks from Dell's Solutions Enabler 10.x guides, events and audit records, and what to collect for Dell Support."
---
# PowerMax — Diagnostics


<div class="kb-summary">
Read-only PowerMax diagnostics with SYMCLI commands from Dell's Solutions Enabler 10.x guides: array and director state, capacity, devices, masking, replication, events and audit, plus what to collect before calling Dell Support.

*Applies to: PowerMax 2500 / 8500*
</div>

![PowerMax — Diagnostics](../../../../../assets/storage-dell-powermax-troubleshooting-diagnostics.svg)

## Before you begin

<!-- b1-pm2 -->
Commands come from Dell's **Solutions Enabler 10.5 Array Controls and Management CLI User Guide**, the **SE 10.0
TimeFinder SnapVX** and **SE 10.4 SRDF Family** CLI guides. All commands here only **read** information. Replace
`<SymmID>` with your array's ID. Nothing was run on a real array, so no sample output is shown.

## Step 1: Array and Directors

```text
symcli
symcfg list
symcfg list -v -sid <SymmID>
symcfg list -dir all -sid <SymmID>
```

`symcli` shows the Solutions Enabler version. If an array or devices you expect are missing, run `symcfg discover`
to rebuild the host's SYMAPI database (it doesn't change the array).

## Step 2: Capacity

```text
symcfg -sid <SymmID> list -srp -detail
symcfg list -srp -demand -type sg -sid <SymmID>
symdisk list -dskgrp_summary -sid <SymmID>
```

## Step 3: Devices and Host Access

```text
symsg show <SgName> -sid <SymmID>
symdev show <dev> -sid <SymmID>
symaccess -sid <SymmID> show view <ViewName> -detail
symaccess -sid <SymmID> list no_assignments
syminq
```

## Step 4: Replication

```text
symsnapvx -sid <SymmID> list
symrdf list -sid <SymmID>
symrdf -g <DgName> query
```

## Step 5: Events and Audit Records

```text
symevent list -sid <SymmID> -start 12:00 -end 15:00 -v
symaudit list -sid <SymmID> -start_date 01/02/2026:12:00:00 -end_date 01/02/2026:12:15:00 -v
```

The audit log records changes made to the array; use it to find what changed before the problem started.

## Performance

The Solutions Enabler guides we checked don't document a statistics command. Use Unisphere for PowerMax's performance
views, and ask Dell Support what performance data they need.

## Files on the Management Host

| Item | Default on UNIX (from the guide) |
|---|---|
| SYMAPI configuration database | `/var/symapi/db/symapi_db.bin` |

Dell's guides note SYMCLI operations can fail if the `storapid` daemon isn't running. Daemons are managed with
`stordaemon`; the guide's example for reading a daemon's log is:

```text
stordaemon showlog storgnsd -lines 200
```

## Before Calling Dell Support

1. The array ID (`symcfg list`) and Solutions Enabler version (`symcli`)
2. Output of `symcfg list -v -sid <SymmID>` and `symcfg list -dir all -sid <SymmID>`
3. For replication problems: `symrdf -g <DgName> query` or the SnapVX listing
4. The events and audit records for the time of the problem
5. When it started, what changed, and the business impact

See [Escalation](escalation.md).

## Verify resolution

- The original symptom has stopped
- `symevent list` shows no new related events

---

## See also

- [Powermax — Common Issues](../common-issues/)
- [Powermax — Escalation](../escalation/)
- [Powermax — Health Checks](../../operations/health-checks/)
