---
tags:
  - inventory
  - vmware
  - reference
description: "List all ESX hosts with PowerCLI: model, version, build, CPU, memory and state, plus a template and a checklist."
---
# VMware — Host Inventory

<div class="kb-summary">
A template for your ESX hosts, and a script that fills in most of it.

*Applies to: vSphere 8 and 9*
</div>

!!! note "The rows are examples"
    All names, addresses and numbers in the tables are invented. Copy the table and fill in your own. **Don't put real addresses, account names or gaps in your protection on a public page.**

| Host | Cluster | Model | Serial number | Version and build | Hardware support ends | State | Notes |
|---|---|---|---|---|---|---|---|
| `esx-01.example.com` | `cl-prod-01` | *model* | *number* | 8.0 U3, build | YYYY-MM-DD | Connected | |

## Fill it with a script

Connect with PowerCLI first. It asks for your password:

```powershell
Connect-VIServer -Server vcenter.example.com
```

A read-only account is enough for this.

```powershell
Get-VMHost | Select-Object Name, @{N='Cluster';E={$_.Parent.Name}}, Manufacturer, Model,
  Version, Build, NumCpu, MemoryTotalGB, ConnectionState,
  @{N='Started';E={$_.ExtensionData.Runtime.BootTime}} |
  Sort-Object Cluster, Name | Export-Csv ./hosts.csv -NoTypeInformation
```

`NumCpu` is the number of **cores**, without hyperthreading.

**Hosts in one cluster should have the same build.** This shows clusters that don't:

```powershell
Get-Cluster | ForEach-Object {
  $b = $_ | Get-VMHost | Select-Object -ExpandProperty Build -Unique
  if (@($b).Count -gt 1) { "$($_.Name): $($b -join ', ')" }
}
```

No output is good.

## When you add a host

- [ ] The model, network cards and storage cards are in the [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/) for your version
- [ ] Firmware and drivers are at your standard
- [ ] DNS works in both directions, and the time is right
- [ ] Logs go to a central server, and not only to the host's own disk
- [ ] The host can see the same datastores and networks as the others
- [ ] A test VM can move to it and back
- [ ] Remote management (iDRAC, iLO) works, with its default password changed

## Verify

The script shows every host as `Connected`, or you know why not.
