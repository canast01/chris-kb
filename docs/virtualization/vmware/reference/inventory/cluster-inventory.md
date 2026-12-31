---
tags:
  - inventory
  - vmware
  - reference
description: "List all vSphere clusters with PowerCLI: hosts, HA, DRS, EVC, CPU and memory, plus a template and a checklist."
---
# VMware — Cluster Inventory

<div class="kb-summary">
A template for your clusters, and a script that fills in most of it.

*Applies to: vSphere 8 and 9*
</div>

!!! note "The rows are examples"
    All names, addresses and numbers in the tables are invented. Copy the table and fill in your own. **Don't put real addresses, account names or gaps in your protection on a public page.**

| Cluster | Purpose | Hosts | HA | DRS | Storage | Owner | Notes |
|---|---|---|---|---|---|---|---|
| `cl-prod-01` | Production | 8 | On | Fully automated | vSAN | Platform team | |
| `cl-mgmt-01` | Management | 4 | On | Fully automated | vSAN | Platform team | vCenter and NSX run here |

## Fill it with a script

Connect with PowerCLI first. It asks for your password:

```powershell
Connect-VIServer -Server vcenter.example.com
```

A read-only account is enough for this.

```powershell
Get-Cluster | Select-Object Name, HAEnabled, HAAdmissionControlEnabled, DrsEnabled,
  DrsAutomationLevel, VsanEnabled, EVCMode,
  @{N='Hosts';E={($_ | Get-VMHost).Count}},
  @{N='CpuGHz';E={[math]::Round((($_ | Get-VMHost) | Measure-Object CpuTotalMhz -Sum).Sum/1000)}},
  @{N='MemoryGB';E={[math]::Round((($_ | Get-VMHost) | Measure-Object MemoryTotalGB -Sum).Sum)}} |
  Export-Csv ./clusters.csv -NoTypeInformation
```

CPU and memory are the **total** of all hosts. For planning, take away the host that may fail.

## When you add a cluster

- [ ] The name follows your [standards](../standards/index.md)
- [ ] vSphere HA is on, **with admission control**, so there's room when a host fails
- [ ] DRS is on. Production clusters normally use *fully automated*, and updates need it to empty the hosts
- [ ] EVC is set **before** the first VM starts. Later, you may have to turn VMs off
- [ ] vSAN health is green, if you use it
- [ ] Monitoring and backup know the cluster

## Verify

The number of rows is the same as the number of clusters in vCenter, and every row has an owner.
