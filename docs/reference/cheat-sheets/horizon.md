---
tags:
  - horizon
  - vmware
  - cli-reference
description: "Omnissa Horizon 8 commands to look at health, machines, users and agents with vdmadmin, and at pools and sessions with PowerShell."
---
# Horizon Cheat Sheet

<div class="kb-summary">
Commands to look at Horizon 8: health, machines, users, agents, pools and sessions. All of them only read. Syntax from Omnissa.

*Applies to: Omnissa Horizon 8 (administration guide 2606)*
</div>

## vdmadmin

Run these on a Connection Server, as an administrator. The program is in `C:\Program Files\Omnissa\Horizon\Server\tools\bin`.

| Command | What it shows |
|---|---|
| `vdmadmin -H -list -xml` | Health monitors |
| `vdmadmin -H -list -monitorid VCMonitor -xml` | Health of the vCenter connections |
| `vdmadmin -M -m desktop01 -csv` | One machine: pool, state, assigned user, path |
| `vdmadmin -M -u CORP\jo -d pool01 -xml` | The machine of one user in a pool |
| `vdmadmin -U -u CORP\jo -xml` | One user: groups, desktops, administrator roles |
| `vdmadmin -A -getstatus -d pool01 -m desktop01` | Status of Horizon Agent |
| `vdmadmin -A -getversion -d pool01` | Version of Horizon Agent |
| `vdmadmin -O -lu` | Desktops of users who no longer have the right to use them |
| `vdmadmin -I -list` | Reports that you can create |

`-M` doesn't show whether a user is connected. Look in Horizon Console for that.

!!! danger "These letters change something"
    - `-S` **removes a Connection Server** from the configuration. It isn't a summary
    - `-L` assigns a desktop to a user, or takes it away. It isn't a list
    - `-N` changes which domains users can select

## PowerShell

You need two modules from Omnissa. The first one connects, the second one has the other commands and is on [GitHub](https://github.com/euc-oss/euc-samples/tree/main/Horizon-Samples/Omnissa.Horizon.Helper).

```powershell
Import-Module Omnissa.VimAutomation.HorizonView
Import-Module Omnissa.Horizon.Helper
Connect-HVServer -Server cs01.example.com -Credential (Get-Credential)

Get-HVPool                            # all desktop pools
Get-HVPool -PoolName pool01           # one pool
Get-HVMachine -PoolName pool01        # machines in a pool
Get-HVMachineSummary -PoolName pool01 # the same, shorter
Get-HVLocalSession                    # sessions in this pod

Disconnect-HVServer -Server cs01.example.com
```

Commands that start with `Remove-`, `Reset-` or `Set-` can end sessions or delete desktops. A user can lose unsaved work. Talk to the user and the Horizon team first.

## See also

- [Horizon: commands](../../virtualization/vmware/products/horizon/operations/cli-reference.md)
- [Horizon: health checks](../../virtualization/vmware/products/horizon/operations/health-checks.md)
- [All vdmadmin options (Omnissa)](https://docs.omnissa.com/Horizon-Administration-V2606/vdmadminCommandOptions/)
- [PowerShell commands (Omnissa)](https://developer.omnissa.com/horizon-powercli/)
