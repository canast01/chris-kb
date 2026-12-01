---
tags:
  - horizon
  - operations
description: "Top-10 Horizon commands for desktop pool management, agent control, and session operations via vdmadmin and PowerShell."
---
# Horizon Cheat Sheet

*Applies to: All products*

<div class="kb-summary">
Top-10 Horizon commands for desktop pool management, agent control, and session operations via <code>vdmadmin</code> and PowerShell.
</div>
![Horizon Cheat Sheet](../../assets/reference-cheat-sheets-horizon.svg)

## vdmadmin (Connection Server command line)

```bash
# Run on Connection Server as Administrator
vdmadmin -L                                    # list all pools and desktops
vdmadmin -S -pool_id mypool                    # summary of pool mypool
vdmadmin -N -pools                             # entitlements (user→pool mappings)

# Agent and machine ops
vdmadmin -A -dns desktop01.lab.local          # machine detail (state, pool, user)
```


```text title="Expected output"
Pool: mypool
  Display Name: My Pool
  Type: Dedicated
  State: Available
  Total Machines: 24
  Available: 18
  In Use: 6

Pool Summary for mypool:
  Pool ID: mypool
  Machine Type: Windows 10
  Provisioning: Manual
  Sessions: 6/24

User Entitlements:
  domain\jsmith → mypool (Dedicated)
  domain\achen → mypool (Floating)
  domain\mrodriguez → engineering_pool (Dedicated)
  ...

Machine Details: desktop01.lab.local
  State: Available
  Pool: mypool
  Current User: None
  IP Address: 192.168.1.45
  Last Heartbeat: 2024-01-15 14:32:18
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Pool mypool not found` | Verify the pool ID exists with `vdmadmin -L` and check for typos in the pool name. |
    | `Error: Access Denied. Administrator privileges required` | Run the Command Prompt as Administrator or use an account with Horizon administrator role. |
    | `Error: Machine desktop01 is currently in use by domain\username` | **Stop. Don't log the user off to remove the machine.** Check with them, protect their data and get help from the Horizon team. |

## PowerShell (VMware.Hv.Helper module)

!!! danger "Commands removed from this page"
    They could end sessions, remove or delete desktops, or take away a user's assigned desktop. That can lose unsaved work or user data. Protect the data and get help from the Horizon team first. This is a general safety rule, not a vendor procedure.

```powershell
Import-Module VMware.Hv.Helper
Connect-HVServer -Server cs.lab.local -Credential (Get-Credential)

# Pools and desktops
Get-HVPool                                     # list all desktop and app pools
Get-HVMachine -PoolName mypool                 # machines in a pool
Get-HVLocalSession                             # active sessions on this CS

# Machine lifecycle
Add-HVMachine -PoolName mypool -MachineCount 5 # add machines to pool
```

## See also

- [Horizon Operations](../../../virtualization/vmware/products/horizon/operations/procedures/)
- [Horizon Troubleshooting](../../../virtualization/vmware/products/horizon/troubleshooting/common-issues/)
