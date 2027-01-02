---
tags:
  - internals
  - vmware
search:
  boost: 1.5
description: "How rights work in vCenter: sign-in, roles, which permission wins, global permissions, service accounts and a quarterly check."
---
# vSphere Permissions

<div class="kb-summary">
Who may do what, and where. And which permission wins when there are several.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "Who?\nA group from AD"
r: "What?\nA role"
o: "Where?\nA folder"
x: "Permission"
c: "Also for everything\nbelow it"
p -> x
r -> x
o -> x
x -> c: "Propagate"
```

## In Short

- Give rights to **groups**, never to single people
- Set them on **folders**, never on single machines
- Give as little as possible. **Clone** a sample role before you change it
- Keep `administrator@vsphere.local` for emergencies

## Which Permission Wins?

1. **The closest one.** A permission on the machine replaces everything from the folder above.
2. **Same object: the user beats the group.**
3. **Same object, several groups:** the rights are added together.
4. **Nothing found:** no access.

!!! warning "A new permission can take rights away"
    The group *PowerOn* has rights on a folder. The group *Snapshots* has rights on one machine in it. Someone in both groups can now take snapshots of this machine, but **can't power it on any more**.

**A machine has two parents:** its folder, and its host, cluster or resource pool. It gets rights from both.

Source: [Multiple permissions](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/vsphere-permissions-and-user-management-tasks/multiple-permission-settings.html).

## Hide a Machine

**Best:** don't give rights so high up. **Otherwise:** set the role **No Access** for this group directly on the machine.

It isn't a sure block. Someone still gets in through another group on the same object, a permission of their own, or the second parent. So test it with a real account.

## Roles

| Role | For |
|---|---|
| **Administrator** | Everything. Can't be changed |
| **Read Only** | Look, don't touch. Good for monitoring |
| **No Access** | Hide something |
| Virtual Machine User | Console and power. Good for a helpdesk |
| Virtual Machine Power User | Also change machines and take snapshots |
| Resource Pool Administrator | Look after one pool |
| Datastore Consumer, Network Administrator | Use storage, or networks |

The first three are fixed. The others are examples: **clone** them, because you can't reset them.

## An Example

| Who | Role | Where |
|---|---|---|
| vSphere team | Administrator | Datacenter |
| Operators | Virtual Machine Power User | Folder *Production* |
| Helpdesk | Virtual Machine User | Folder *Production* |
| App team | Own role: power, console | Folder of the app |
| Monitoring | Read Only | vCenter, with Propagate |
| Backup | The role from the guide of the product | Datacenter |

One folder for each environment, such as *Production*, *Test* and *DR*, keeps mistakes small.

??? info "PowerCLI: make a role and give it to a group"

    ```powershell
    New-VIRole -Name "AppTeam-VM-Operator" -Privilege (Get-VIPrivilege -Id `
      VirtualMachine.Interact.PowerOn, VirtualMachine.Interact.PowerOff,
      VirtualMachine.Interact.Reset, VirtualMachine.Interact.ConsoleInteract,
      VirtualMachine.State.CreateSnapshot, VirtualMachine.State.RemoveSnapshot,
      Global.CancelTask)

    New-VIPermission -Entity (Get-Folder "Production-Apps") -Principal "CORP\appteam-ops" `
      -Role (Get-VIRole "AppTeam-VM-Operator") -Propagate $true
    ```

??? info "What the groups of privileges mean"

    | Starts with | Allows |
    |---|---|
    | `VirtualMachine.Interact` | Power, console, USB |
    | `VirtualMachine.Config` | Disks, CPU, memory, name |
    | `VirtualMachine.Inventory` | Create, register, delete, move |
    | `VirtualMachine.Provisioning` | Clone, templates, export |
    | `VirtualMachine.State` | Snapshots |
    | `Host.Config` | Network, storage and settings of a host |
    | `Datastore` | Browse files, use space |
    | `Resource` | Pools, vMotion |
    | `Sessions` | Act as someone else. Almost never give this |

## Global Permissions

They work in **every** linked vCenter, and also for tags and content libraries: **Administration → Access Control → Global Permissions**.

- Use very few. One mistake counts everywhere
- Without **Propagate**, they give no access to the inventory
- A permission on an object beats the global one

Source: [Global permissions](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/vsphere-permissions-and-user-management-tasks/global-permissions.html).

## Where Do Users Come From?

| Source | Use it? |
|---|---|
| **Federation** (Entra ID, Okta, AD FS, PingFederate) | **Yes.** Best for a second factor: [how](../vsphere-security/index.md#identity-federation) |
| **Active Directory over LDAPS** | Yes |
| OpenLDAP | For other directories |
| Integrated Windows Authentication | **No.** Deprecated since 7.0, and gone in 9.0. Leave it before you upgrade |
| `vsphere.local` | Only emergencies, and vCenter itself |

For the account that connects to AD: read-only, LDAPS on port 636, and a **reminder before its password ends**. After that day, nobody from AD can sign in. Watch the certificate of the domain controllers too.

```bash
# On vCenter, as root. ldap:// is not encrypted, ldaps:// is
/opt/vmware/bin/sso-config.sh -get_identity_sources
```

**Accounts in `vsphere.local`:** the password ends after 90 days. After 5 wrong tries in 3 minutes, the account is locked for 5 minutes. These are the defaults: **Administration → Single Sign On → Configuration → Local Accounts**.

## Accounts for Programs

- One account for each program, and **never** `administrator@vsphere.local`
- Write down what it's for, who owns it, and when the password changes
- No normal sign-in to Windows with it

**Solution users** are different: vCenter's own services use them, with certificates. Don't change or delete them. If their certificates end, vCenter stops working.

??? info "See the solution users and the end of a certificate"

    ```bash
    /usr/lib/vmware-vmafd/bin/dir-cli service list
    /usr/lib/vmware-vmafd/bin/vecs-cli entry getcert --store vpxd --alias vpxd | openssl x509 -noout -dates
    ```

    Repeat the second one with `machine`, `vpxd-extension`, `vsphere-webclient` and `wcp`. To replace them: [Certificate Chain](../certificate-chain/index.md).

## Check Every Three Months

- [ ] Only groups have rights, and no single people
- [ ] No rights directly on machines
- [ ] You know every entry in *Global Permissions*
- [ ] Nobody uses `administrator@vsphere.local` every day
- [ ] All sources use `ldaps://`
- [ ] Old accounts in `vsphere.local` are gone
- [ ] Certificates are good for 90 more days

```powershell
# Who changed rights or roles in the last 7 days?
Get-VIEvent -Start (Get-Date).AddDays(-7) -MaxSamples 100000 |
  Where-Object { $_.GetType().Name -match '^(Permission|Role)' } |
  Select-Object CreatedTime, UserName, FullFormattedMessage
# All roles with their privileges, to compare with last time
Get-VIRole | ForEach-Object { $r = $_; $r.PrivilegeList | ForEach-Object {
  [PSCustomObject]@{ Role = $r.Name; Privilege = $_ } } } |
  Export-Csv -Path "vsphere-roles.csv" -NoTypeInformation
```

vCenter deletes old events, so send them to a log server.

## Common Mistakes

| Mistake | What happens |
|---|---|
| Rights on vCenter itself, with *Propagate* | The group gets everything |
| Removing *No Access* | The rights from above come back |
| Moving a machine to another folder | It gets the rights of the new folder |
| Rights on single machines | New machines don't have them, and nobody finds them again |

## See also

- [vSphere Security](../vsphere-security/index.md)
- [vCenter — Access Control](../../products/vcenter/security/access-control.md)
- [Certificate Chain](../certificate-chain/index.md)
