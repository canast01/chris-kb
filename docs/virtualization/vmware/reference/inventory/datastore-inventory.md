---
tags:
  - inventory
  - vmware
  - reference
description: "List all vSphere datastores with PowerCLI: type, size, free space and hosts, plus limits and a checklist."
---
# VMware — Datastore Inventory

<div class="kb-summary">
A template for your datastores, and a script that shows which ones are nearly full.

*Applies to: vSphere 8 and 9*
</div>

!!! note "The rows are examples"
    All names, addresses and numbers in the tables are invented. Copy the table and fill in your own. **Don't put real addresses, account names or gaps in your protection on a public page.**

| Datastore | Type | Storage system | Size | Used | Clusters | Owner | Notes |
|---|---|---|---|---|---|---|---|
| `ds-prod-fc-01` | VMFS 6 | *array and LUN ID* | 20 TB | 60% | `cl-prod-01` | Storage team | |
| `ds-iso-nfs-01` | NFS 3 | *server and path* | 5 TB | 40% | All | Platform team | ISO files only |

## Fill it with a script

Connect with PowerCLI first. It asks for your password:

```powershell
Connect-VIServer -Server vcenter.example.com
```

A read-only account is enough for this.

```powershell
Get-Datastore | Select-Object Name, Type, FileSystemVersion, State,
  @{N='SizeGB';E={[math]::Round($_.CapacityGB)}},
  @{N='FreeGB';E={[math]::Round($_.FreeSpaceGB)}},
  @{N='UsedPct';E={[math]::Round(100*(1-$_.FreeSpaceGB/$_.CapacityGB))}},
  @{N='Hosts';E={$_.ExtensionData.Host.Count}} |
  Sort-Object UsedPct -Descending | Export-Csv ./datastores.csv -NoTypeInformation
```

## Limits

These are examples, not vendor limits. vCenter's own alarm warns at **75%** and turns red at **85%** by default.

| Used | Do |
|---|---|
| 75% | Look for old snapshots and unused VMs. Plan more space |
| 85% | Add space or move VMs this week |
| 95% | **Act now.** When it's full, VMs that need more space stop |

- **Thin disks can fill a datastore although nobody adds a VM.** Compare the space you have promised with the size
- The storage system can be full before the datastore is. Check both
- vSAN needs free space for repairs, so use its own capacity view

## When you add a datastore

- [ ] Only the right hosts can see it, and **all** hosts of the cluster can
- [ ] New block datastores use VMFS 6
- [ ] Every host has more than one path, and the vendor's path settings
- [ ] Monitoring watches the free space
- [ ] The storage team knows what it's for

## Verify

Every datastore in use has the state `Available` and an owner, and the number of hosts is what you expect.
