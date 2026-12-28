---
tags:
  - reference
  - vmware
description: "A short daily check of alarms, hosts, storage, backups and snapshots, with scripts that only read."
---
# Daily Check

<div class="kb-summary">
A short check at the start of the day. It finds most problems before users do.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Alarms"
b: "Hosts and clusters"
c: "Storage and vSAN"
d: "Backups"
e: "Old snapshots"
f: "Anything wrong?" {shape: diamond}
g: "Open a ticket\nwith an owner"
h: "Done"

a -> b -> c -> d -> e -> f
f -> g: yes
f -> h: no
```

## 1. Alarms

In vCenter, open the **alarms** panel. Look at red first, then yellow. **Acknowledging an alarm doesn't fix it**, so write down who works on it.

## 2. Hosts and clusters

```powershell
# Hosts that aren't in normal use
Get-VMHost | Where-Object ConnectionState -ne 'Connected' |
  Select-Object Name, ConnectionState

# HA and DRS must be on
Get-Cluster | Select-Object Name, HAEnabled, HAAdmissionControlEnabled, DrsEnabled, DrsAutomationLevel
```

A host in **Maintenance** needs a reason and an end date.

## 3. Storage

```powershell
# Datastores that are more than 75% full
Get-Datastore | Where-Object CapacityGB -gt 0 |
  Select-Object Name, @{N='FreeGB';E={[math]::Round($_.FreeSpaceGB)}},
    @{N='UsedPct';E={[math]::Round(100 * (1 - $_.FreeSpaceGB / $_.CapacityGB))}} |
  Where-Object UsedPct -gt 75 | Sort-Object UsedPct -Descending
```

An older version of this script had a mistake, so it could miss datastores that were nearly full. Replace your copy.

For vSAN, open **Cluster → Monitor → vSAN → Skyline Health**.

## 4. Backups

In the backup tool, check for jobs that failed, **and for jobs that didn't run at all**. Check the vCenter backup too: `https://<vcenter>:5480` **→ Backup**.

## 5. Old snapshots

```powershell
# Broadcom advises 72 hours at most
Get-VM | Get-Snapshot | Where-Object Created -lt (Get-Date).AddDays(-3) |
  Select-Object VM, Name, Created, @{N='GB';E={[math]::Round($_.SizeGB, 1)}}
```

Some backup snapshots don't show up here ([KB 318825](https://knowledge.broadcom.com/external/article/318825)). A **consolidation needed** warning on the VM is a sign of that.

## 6. Hand over

Every problem gets **a ticket, an owner and a date**. If the same alarm comes back for days, look for the cause.

## See also

- [Morning health check](../../operations/morning-health-check/index.md)
- [Emergency checks](emergency-checks.md)
- [Snapshots](snapshot-quick-reference.md)
