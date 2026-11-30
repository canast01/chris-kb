---
tags:
  - powercli
  - security
  - vmware
description: "How to review vCenter access and create roles with only the access they need."
---
# PowerCLI — Access Control

<div class="kb-summary">
How to review vCenter access and create roles with only the access they need.

*Applies to: VCF PowerCLI 9.1*
</div>
![PowerCLI — Access Control](../../../../../assets/virtualization-vmware-powercli-security-access-control.svg)

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

!!! danger "Automation-ReadOnly wasn't read-only"
    The old role could also **create VMs and rename snapshots**. If you created it, check
    who has it, and replace it with a real read-only role.

## Audit Existing Permissions

In these examples, `$conn` is one vCenter connection. See
[Sign in](authentication.md#sign-in).

```powershell
Get-VIRole -Server $conn | Select-Object Name, IsSystem
Get-VIPermission -Server $conn | Select-Object Entity, Principal, Role, Propagate
```

This lists permissions, **not each person's full access**. They can also have access
through groups, parent objects or global permissions. Check those in vCenter too.

## Create a Read-Only Role

Copy the built-in read-only role, then check what the new role can do:

```powershell
$privileges = Get-VIPrivilege -Role Readonly -Server $conn
New-VIRole -Name 'Automation-ReadOnly-v2' -Privilege $privileges -Server $conn -WhatIf

# After approval
New-VIRole -Name 'Automation-ReadOnly-v2' -Privilege $privileges -Server $conn
(Get-VIRole -Name 'Automation-ReadOnly-v2' -Server $conn).PrivilegeList
```

For a role that makes changes, add **one privilege at a time** and test it. Access to
change snapshots or run guest commands is powerful, so add it only if you need it.

## Assign a Role

Find **exactly one** object, and limit the role to the smallest area you can. With
`-Propagate:$true`, the role also applies to everything below it:

```powershell
$target = @(Get-Cluster -Name 'Production' -Server $conn | Where-Object Name -eq 'Production')
if ($target.Count -ne 1) { throw "Found $($target.Count) clusters" }

$role = Get-VIRole -Name 'Automation-ReadOnly-v2' -Server $conn
New-VIPermission -Entity $target[0] -Principal 'DOMAIN\svc-report' -Role $role -Propagate:$false -Server $conn -WhatIf
```

Check the account, role and object. After approval, run the last line again without
`-WhatIf`. Then sign in as that account, and test what it can **and can't** do.

## Modify and Remove Permissions

Don't use wildcards or turn off the confirmation. Make sure **another admin can still sign
in**, and save the current permission first:

```powershell
$permission = @(Get-VIPermission -Entity $target[0] -Server $conn | Where-Object { $_.Principal -eq 'DOMAIN\old-account' })
$permission | Format-List
if ($permission.Count -ne 1) { throw "Found $($permission.Count) permissions" }
Remove-VIPermission -Permission $permission[0] -WhatIf

# After approval. Read the confirmation
Remove-VIPermission -Permission $permission[0]
```

See [roles and permissions](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/vcenter-server-and-host-management/create-a-vsphere-role-and-assign-permissions-to-a-user.html).

---

## See also

- [PowerCLI — Authentication](../authentication/)
- [PowerCLI — Hardening](../hardening/)
