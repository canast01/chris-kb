---
tags:
  - inventory
  - vmware
  - reference
description: "Find VMs without a backup: a template, a PowerCLI script to compare lists, and a log for restore tests."
---
# VMware — Backup Coverage

<div class="kb-summary">
Find out which VMs have no backup, and prove that the others can be restored.

*Applies to: vSphere 8 and 9*
</div>

!!! note "The rows are examples"
    All names, addresses and numbers in the tables are invented. Copy the table and fill in your own. **Don't put real addresses, account names or gaps in your protection on a public page.**

| VM or system | Owner | How important | Backed up by | Keep for | Last good backup | Last restore test |
|---|---|---|---|---|---|---|
| `app-01` | App team | High | Backup product | 30 days | YYYY-MM-DD | YYYY-MM-DD |
| vCenter | Platform team | Critical | **Its own file-based backup** | 14 copies | YYYY-MM-DD | YYYY-MM-DD |
| NSX Manager | Network team | Critical | **NSX's own backup** | 14 copies | YYYY-MM-DD | YYYY-MM-DD |

!!! danger "NSX Manager and Edge nodes"
    Broadcom doesn't support VM snapshots of NSX Manager and Edge nodes. Most backup products use snapshots, so **exclude these VMs** and use NSX's own backup. See [Broadcom KB 433822](https://knowledge.broadcom.com/external/article/433822/virtual-machine-snapshots-are-not-suppor.html).

## Find VMs without a backup

1. Export the list of protected VMs from your backup product to `protected.csv`, with a column `Name`.
2. Compare it with vCenter:

Connect with PowerCLI first. It asks for your password:

```powershell
Connect-VIServer -Server vcenter.example.com
```

A read-only account is enough for this.

```powershell
$safe = (Import-Csv ./protected.csv).Name
Get-VM | Where-Object { $_.Name -notin $safe -and $_.Name -notlike 'vCLS*' } |
  Select-Object Name, PowerState, @{N='Cluster';E={$_.VMHost.Parent.Name}} |
  Export-Csv ./no-backup.csv -NoTypeInformation
```

3. Ask the owner of each VM in `no-backup.csv`. **"No backup" must be a decision, not an accident.**

The names must be the same in both lists. Two VMs with the same name can hide a gap.

## Decisions: no backup

| VM | Why not | Who decided | Look again on |
|---|---|---|---|
| `build-01` | Built new every day | *role or team* | YYYY-MM-DD |

## Restore tests

| System | Date | What was restored | Time needed | Who checked the data | Result |
|---|---|---|---|---|---|
| `app-01` | YYYY-MM-DD | Whole VM, in a network without connections | | App team | |

- The **owner of the app** checks the data. A VM that starts isn't proof
- Restore into a separate network, so the copy can't talk to the real systems
- Test vCenter and NSX too. You need them first in a real disaster

## Verify

`no-backup.csv` holds only VMs that are in your list of decisions, and no restore test is later than your own rule allows.
