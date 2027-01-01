---
tags:
  - security
  - vmware
  - vsan
description: "Who may see and change vSAN: vCenter roles, storage policy rights, the witness host and regular reviews."
---
# vSAN — Access Control

<div class="kb-summary">
vSAN has no users of its own. You control access with roles in vCenter.

*Applies to: vSAN 9.x (VCF/VVF 9) and vSAN 8.0 U3 (support ends 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

g: "Group in Active Directory"
r: "Role: a list of rights"
o: "Object: the cluster"
g -> r -> o
```

A permission joins the three: **this group** has **this role** on **this object**.

## Before you begin

- **Access:** *Administrator* in vCenter
- **Way back:** write down the old permission, and keep a second administrator signed in
- **Test:** try the new role with a test user first

## Which Role for Whom

| Who | Role |
|---|---|
| Monitoring, auditors | *Read-only*, which already exists |
| People who run virtual machines | Your normal operator role, plus `StorageProfile.View` to choose a policy |
| People who design storage policies | Your own role with `StorageProfile.Update` |
| People who change disks, hosts or the cluster | *Administrator* on this cluster, or your own role with the host and cluster rights you tested |
| People who manage the key provider | A separate role with the *Cryptographic operations* rights |

Give roles to **groups**, not to single people.

These are the rights behind it:

| Name in the vSphere Client | Name in PowerCLI |
|---|---|
| View VM storage policies | `StorageProfile.View` |
| Update VM storage policies: make, change and delete | `StorageProfile.Update` |
| Place files on a datastore | `Datastore.AllocateSpace` |
| New encryption keys for a vSAN cluster | `Vsan.Cluster.ShallowRekey` |
| Manage key providers | `Cryptographer.ManageKeyServers` |

All of them are in [Broadcom's list of rights](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/defined-privileges.html).

## Make a Role

This role can design storage policies, but can't touch hosts or disks:

```powershell
$ids = 'System.Anonymous', 'System.Read', 'System.View', 'StorageProfile.View', 'StorageProfile.Update'
New-VIRole -Name 'vSAN-Policy-Admin' -Privilege (Get-VIPrivilege -Id $ids)
```

Is a name wrong? Then `Get-VIPrivilege` shows an error. Look for the right one with `Get-VIPrivilege | Where-Object Id -like '*Storage*'`.

## Give the Role to a Group

Storage policies belong to the whole vCenter. So this role goes to the top level:

```powershell
New-VIPermission -Entity (Get-Folder -NoRecursion) -Principal '<DOMAIN>\<group>' -Role 'vSAN-Policy-Admin' -Propagate:$true
```

For a role that is about one cluster, use `-Entity (Get-Cluster '<cluster>')`.

!!! warning "The closer permission wins"
    A permission on the cluster replaces the one from above **for the same group**. If a person is in two groups on the same object, they get the rights of both. A permission for one person beats the ones for their groups on that object.

## Keep Policies Safe

Someone who can change a policy can lower the protection of every virtual machine that uses it. The change can also move a lot of data at once.

- Only the storage team gets `StorageProfile.Update`
- Before a change, look at which virtual machines use the policy

## The Witness Host

- It's managed by the same vCenter as the cluster, but stands outside of it
- Give only the vSAN team rights to change it. *Read-only* is enough for everyone else
- Run no virtual machines on it

## Keep These Apart

| One person shouldn't have both | Why |
|---|---|
| vSAN administration and key management | Together they can read or lock all encrypted data |
| Backup administration and vCenter administration | Together they can delete the data and its copies |

For emergencies, keep the passwords for `administrator@vsphere.local` and the root accounts in a password safe. Change them after each use.

## Check Every Three Months

```powershell
Get-VIPermission |
    Select-Object @{N='Object'; E={$_.Entity.Name}}, Principal, Role, Propagate |
    Export-Csv -Path .\permissions.csv -NoTypeInformation
```

Look for people who left, single people instead of groups, and service accounts with the role `Admin`. That's how PowerCLI names the Administrator role.

## See also

- [vSAN — Authentication](authentication.md)
- [vSAN — Hardening](hardening.md)
- [vCenter — Access Control](../../vcenter/security/access-control.md)
