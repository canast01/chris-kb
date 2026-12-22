---
tags:
  - internals
  - vmware
description: "vSphere access control is built on a layered permission model: SSO handles authentication, roles define what actions are allowed, and permissions bind a..."
---
# vSphere Permissions Model — SSO, Roles, Inheritance, and Least Privilege

<div class="kb-summary">
vSphere access control is built on a layered permission model: SSO handles authentication, roles define what actions are allowed, and permissions bind a role to a user or group on a specific inventory object. This page covers the full stack — SSO domains and identity sources, built-in and custom roles, permission inheritance and propagation rules, global permissions, solution user certificates, service account patterns, and practical least-privilege designs for production environments.

*Applies to: vSphere 7.x / 8.x*
</div>

---

## Authentication Layer — SSO and Identity Sources

### vCenter Single Sign-On (SSO)

SSO is the authentication broker for all vSphere components. Every login to vCenter, ESXi (via vCenter), and other VMware products goes through SSO. It issues SAML tokens that components exchange after initial authentication.

**SSO domain:** `vsphere.local` is the default. It contains:

- Built-in administrator account: `administrator@vsphere.local`
- Built-in groups: `Administrators`, `CAAdmins`, `ActAsUsers`, `LicenseService.Administrators`
- Solution users (machine accounts for vCenter services)

> Never use `administrator@vsphere.local` for day-to-day operations. It bypasses AD group policies, its activity does not appear in AD audit logs, and everyone who knows the password looks the same in the logs. Use it only for break-glass recovery.

### Identity Sources

| Type | Status |
|---|---|
| **AD over LDAP** | Works in vSphere 7 and 8. Use LDAPS so passwords are encrypted |
| **Identity provider federation** (AD FS, Okta, Entra ID, PingFederate) | Best choice for multi-factor sign-in. See [Identity Federation](../vsphere-security/#identity-federation) |
| **OpenLDAP** | For directories other than AD |
| **Integrated Windows Authentication** | **Deprecated in vSphere 8.0.** Don't use it for new setups, and plan to move away from it |
| **vsphere.local** | Built-in accounts, for emergencies and vCenter's own services |

List the identity sources on vCenter, as root. This command only reads:

```bash
/opt/vmware/bin/sso-config.sh -get_identity_sources
```

```text title="What to look for"
Each identity source with its type, domain name and server addresses.
Addresses that start with ldap:// aren't encrypted. Use ldaps:// instead.
```

**For the account that connects to AD:**

- Create a separate, read-only account, such as `svc-vcenter-bind`.
- Use LDAPS (port 636).
- **Plan its password changes.** If the password expires, AD users can't sign in to vCenter.
- Watch the expiry date of the LDAPS certificate too.

Sources: [Broadcom KB 319662](https://knowledge.broadcom.com/external/article/319662/using-the-cli-to-add-or-configure-sso-id.html) and [vSphere 8.0 release notes](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/release-notes/vmware-vsphere-80-release-notes.html).

### SSO Lockout and Password Policies

SSO has its own lockout policy independent of AD:

```text
Default SSO policies (vsphere.local accounts):
  Password: 8+ chars, 1 upper, 1 lower, 1 digit, 1 special
  Max failures before lockout: 5
  Lockout duration: 300 seconds
  Failed attempt window: 180 seconds
  Password expiry: 90 days

Location in vCenter UI:
  Administration → Single Sign On → Configuration → Local Accounts → Policy
```

---

## The Permission Model

A **permission** in vSphere is a triple: `(user_or_group, role, inventory_object)`. It answers: "Who can do What on Which object."

```text
Permission = Principal + Role + Object

Example:
  Principal:  CORP\vsphere-admins (AD group)
  Role:       VM Power User
  Object:     Folder: Production VMs
  Propagate:  Yes (applies to all child objects)
```

### Object Hierarchy (Inheritance Chain)

Permissions propagate down the inventory tree when **Propagate to children** is checked:

```text
Global (root)
  └── vCenter Server
        └── Datacenter
              ├── Cluster
              │     └── ESXi Host
              │           └── VM
              ├── Datastore
              ├── Network
              └── Folder
                    └── VM
```

A permission set on the Datacenter with propagation enabled applies to all objects within it — clusters, hosts, VMs, datastores, and networks. A permission set at the VM level only applies to that VM.

**The permission closest to the object wins.** If a group has `Read Only` on the datacenter and `VM Power User` on one VM, its members get `VM Power User` on that VM and `Read Only` on everything else.

**A VM has two parents:** its folder, and its host, cluster or resource pool. It inherits permissions from both.

---

## Built-In Roles

vCenter has two kinds of built-in role:

- **System roles** (Administrator, Read Only and No Access) can't be changed or deleted.
- **Sample roles** can be. **Clone a sample role before you change it**, because you can't reset it.

| Role | Typical use |
|---|---|
| **No Access** (system) | Hides an object from a user or group that would otherwise inherit access. See the limits below |
| **Read Only** (system) | View objects and their properties — no actions |
| **Administrator** (system) | Full access to all operations |
| **Virtual Machine Power User** | Use and change VMs, including snapshots. Check its privileges before you assign it |
| **Virtual Machine User** | Interact with VM console and devices; cannot change VM config |
| **Resource Pool Administrator** | Manage resource pools and VMs within them |
| **VMware Consolidated Backup User** | Permissions required for backup solutions (snapshot operations, datastore browse) |
| **Datastore Consumer** | Allocate space on datastores; used for storage operations |
| **Network Administrator** | Manage virtual networking objects |

### Sample Roles for Common Scenarios

```text
Helpdesk operator — needs VM console access only:
  Role: Virtual Machine User
  Object: Folder containing all user VMs
  Propagate: Yes

Storage admin — manages datastores, no VM access:
  Role: Custom (Datastore: all privileges, VM: none)
  Object: Datacenter (datastores visible at this level)

L1 infrastructure team — power ops, no provisioning:
  Role: Virtual Machine Power User
  Object: Cluster or Datacenter
  Propagate: Yes
```

---

## Custom Roles

Custom roles let you build precisely scoped permission sets from vSphere's ~350 individual privileges.

```powershell
# PowerCLI — create a custom role
New-VIRole -Name "AppTeam-VM-Operator" `
  -Privilege (Get-VIPrivilege `
    -Id VirtualMachine.Interact.PowerOn,
         VirtualMachine.Interact.PowerOff,
         VirtualMachine.Interact.Reset,
         VirtualMachine.Interact.ConsoleInteract,
         VirtualMachine.State.CreateSnapshot,
         VirtualMachine.State.RemoveSnapshot,
         Global.CancelTask)

# Assign the role to a group on a folder
$folder   = Get-Folder "Production-Apps"
$role     = Get-VIRole "AppTeam-VM-Operator"
$principal = "CORP\appteam-ops"
New-VIPermission -Entity $folder -Principal $principal `
  -Role $role -Propagate $true
```

### Privilege Categories to Know

| Category | Key privileges |
|---|---|
| **VirtualMachine.Config** | Add disk, change CPU/memory, rename, annotate |
| **VirtualMachine.Interact** | Power on/off, console, guest OS operations, inject USB |
| **VirtualMachine.Inventory** | Create, register, delete, move VMs |
| **VirtualMachine.Provisioning** | Clone, deploy from template, export |
| **VirtualMachine.State** | Create/remove snapshots, revert |
| **Host.Config** | Network, storage, firmware, advanced settings |
| **Datastore** | Browse, manage files, allocate space |
| **Resource** | Assign VMs to pools, migrate (vMotion) |
| **Sessions** | Validate session, impersonate — rarely granted |

> **Audit shortcut:** Export current role definitions to CSV regularly. Unexpected privilege additions to custom roles are a common audit finding.

```powershell
# Export all roles and privileges to CSV
Get-VIRole | ForEach-Object {
  $role = $_
  $role.PrivilegeList | ForEach-Object {
    [PSCustomObject]@{
      Role      = $role.Name
      Privilege = $_
    }
  }
} | Export-Csv -Path "/tmp/vsphere-roles-audit.csv" -NoTypeInformation
```

---

## Permission Propagation and Inheritance Rules

### Which Permission Applies

1. **Closest object first.** A permission set on the object itself replaces what it would inherit.
2. **User before group.** On the same object, a permission for the user replaces all permissions from that user's groups.
3. **Several groups are added together.** On the same object, a user in two groups gets the rights of both.
4. **Nothing found:** no access.

!!! warning "A lower permission can take rights away"
    Example: the group *PowerOn* has rights on a folder, and the group *Snapshots* has rights on one VM in it. Someone in both groups can take snapshots of that VM, but **can no longer power it on**, because the permission on the VM replaces the one from the folder.

Source: [How Multiple Permission Settings Work](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/vsphere-permissions-and-user-management-tasks/multiple-permission-settings/multiple-permission-settings.html).

### Hiding Part of the Inventory

Example: *AllEngineers* has Read Only on the datacenter, but must not see the VM `PAYROLL-01`.

- **Best:** don't grant access so high up. Give the group rights only on the folders it needs.
- **Otherwise:** assign **No Access** to the group directly on `PAYROLL-01`.

**No Access isn't an absolute block.** Someone can still get in if:

- they're in another group with rights on the same object, because group rights are added together
- they have their own permission on that object
- you set No Access on only one of the VM's two parents, and the other parent still gives access

Always test with a real user's account.

Source: [Best Practices for Roles and Permissions](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/vsphere-permissions-and-user-management-tasks/best-practices-for-roles-and-permissions.html).

### Common Mistakes

| Mistake | Effect |
|---|---|
| Granting permission at vCenter root without checking propagation | Unintentionally grants access to all datacenters and objects |
| Removing a `No Access` permission without checking | Inherited access comes back |
| Setting permissions on single VMs instead of folders | They're hard to keep track of. New VMs in the folder don't get them |
| Moving a VM to another folder | It gets the new folder's permissions, so people can gain or lose access |
| Using individual user accounts instead of AD groups | Creates unmanageable permission sprawl; use AD groups |

---

## Global Permissions

A global permission applies to **every** vCenter in the same sign-in domain, for example with Enhanced Linked Mode. It also covers shared items such as tags and content libraries.

| Type | Applies to |
|---|---|
| Normal permission | One object in one vCenter, and what's below it |
| Global permission | All objects in every linked vCenter |

- Set them under **Administration → Access Control → Global Permissions**.
- **A permission on a vCenter object overrides a global one**, because it's closer to the object.
- Without **Propagate to children**, a global permission gives no access to the inventory itself.
- Global permissions don't let someone manage sign-in settings. That depends on groups in `vsphere.local`, such as `Administrators`.

**Use very few of them**, mostly for a small admin team and for tags or content libraries. One mistake affects every vCenter.

Sources: [Using Global Permissions](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/vsphere-permissions-and-user-management-tasks/global-permissions.html) and [Understanding Authorization](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/vsphere-security/vsphere-permissions-and-user-management-tasks/understanding-authorization-in-vsphere.html).

---

## Solution Users and Service Accounts

### Solution Users

Solution users are accounts for vCenter's own services. They sign in with certificates instead of passwords. **Don't delete or change them.**

These commands only read:

```bash
# List the solution users
/usr/lib/vmware-vmafd/bin/dir-cli service list

# Show the certificate dates for one of them
/usr/lib/vmware-vmafd/bin/vecs-cli entry getcert \
  --store vpxd --alias vpxd | openssl x509 -noout -dates
```

```text title="What to look for"
dir-cli:   names such as machine-<id>, vsphere-webclient-<id>, vpxd-<id> and vpxd-extension-<id>
openssl:   a notAfter date well in the future
```

Repeat the second command for `machine`, `vpxd-extension`, `vsphere-webclient` and `wcp`.

**If these certificates expire, vCenter services stop working together.** See [Certificate Chain](../certificate-chain/) for how to replace them safely.

### Service Accounts for Automation and Backup

Create dedicated service accounts for each tool that integrates with vCenter:

| Tool type | Recommended role | Scope |
|---|---|---|
| Backup (Veeam, Commvault) | VMware Consolidated Backup User + custom snapshot/datastore privileges | Datacenter or specific folders |
| Monitoring (vROps, Zabbix) | Read Only | vCenter root with propagation |
| Automation (Terraform, Ansible) | Custom role (minimum required privileges) | Per-folder or per-cluster |
| Replication (SRM, vSphere Replication) | Custom SRM role (documented per product) | Datacenter |

```powershell
# PowerCLI — create a read-only monitoring service account permission
$vcUser   = "CORP\svc-vsphere-monitor"
$role     = Get-VIRole "ReadOnly"
$vcRoot   = Get-Folder -NoRecursion   # the top folder of this vCenter
New-VIPermission -Entity $vcRoot `
  -Principal $vcUser -Role $role -Propagate $true
```

**Service account hygiene:**

- Never use `administrator@vsphere.local` for automation — rotation is painful and disruption is total
- Document each service account's purpose, owning team, and rotation schedule in CMDB
- Set AD service accounts to not require interactive logon
- Review service account permissions quarterly

---

## Least-Privilege Design Patterns

### Pattern 1 — Tiered Team Access

```text
Tier       | Principal              | Role                    | Object
-----------|------------------------|-------------------------|------------------
L3 vSphere | CORP\vsphere-l3        | Administrator           | Datacenter
L2 infra   | CORP\vsphere-l2        | Virtual Machine Power User | Cluster
L1 ops     | CORP\vsphere-l1        | Virtual Machine User    | Production Folder
App teams  | CORP\<app-team>        | Custom (power + console) | App Folder
Monitoring | CORP\svc-monitor       | Read Only               | vCenter root
Backup     | CORP\svc-backup        | Custom backup role      | Datacenter
```

### Pattern 2 — Folder-Per-Environment Isolation

```text
Datacenter: CORP-DC
  ├── Folder: PRODUCTION           → CORP\vsphere-prod-admins: Administrator
  │     ├── Folder: PROD-DATABASES → CORP\dba-team: Custom (power, console)
  │     └── Folder: PROD-APP       → CORP\app-team: Virtual Machine User
  ├── Folder: DR                   → CORP\vsphere-l3: Administrator
  └── Folder: DEV-TEST             → CORP\devops: Administrator
                                     (limited blast radius — no prod access)
```

### Pattern 3 — Restricting VM Configuration Changes

Grant power operations without allowing configuration changes:

```powershell
# Custom role: allow power ops + console, deny all config changes
$powerOnly = New-VIRole -Name "Power-Only" `
  -Privilege (Get-VIPrivilege -Id `
    VirtualMachine.Interact.PowerOn,
    VirtualMachine.Interact.PowerOff,
    VirtualMachine.Interact.Reset,
    VirtualMachine.Interact.Suspend,
    VirtualMachine.Interact.ConsoleInteract,
    VirtualMachine.State.CreateSnapshot,
    VirtualMachine.State.RemoveSnapshot,
    VirtualMachine.State.RevertToSnapshot,
    Global.CancelTask,
    System.Anonymous,
    System.Read,
    System.View)
```

---

## Auditing and Compliance

### Event Log — Permission Changes

All permission changes are logged in the vCenter events database:

```powershell
# Permission and role changes in the last 7 days
Get-VIEvent -Start (Get-Date).AddDays(-7) -MaxSamples 100000 |
  Where-Object { $_.GetType().Name -match '^(Permission|Role)' } |
  Sort-Object CreatedTime -Descending |
  Select-Object CreatedTime, UserName, FullFormattedMessage
```

This can take a while on a busy vCenter. If you get exactly 100,000 events back before filtering, look at a shorter period. **vCenter deletes old events**, so send them to a log server if you need to keep them.

### Quarterly Permission Audit Checklist

```text
[ ] No individual user accounts with Administrator role (must be AD groups)
[ ] administrator@vsphere.local has no non-emergency active sessions
[ ] All service accounts have minimum required privileges documented
[ ] Solution user certificates expire > 60 days out
[ ] No permissions set directly on VMs (must be on folders)
[ ] Global permissions list reviewed — no unexpected principals
[ ] Identity sources use LDAPS (not plain LDAP)
[ ] SSO lockout policy is enabled (max failures ≤ 5)
[ ] vCenter SSL certificate expires > 90 days out
[ ] Inactive user accounts (no login > 90 days) removed from vsphere.local
```

---

## Quick Reference — Key Facts

| Topic | Key fact |
|---|---|
| SSO default domain | `vsphere.local` |
| Break-glass account | `administrator@vsphere.local` — never for daily use |
| Which permission applies | The closest object wins. On the same object, user beats group, and groups are added together |
| Hiding an object | Assign `No Access` directly on it, then test it. It isn't an absolute block |
| Global permission storage | SSO directory (not vCenter DB) |
| Solution user auth method | X.509 certificates |
| Certificate lifetime | It varies, so check the real dates |
| Propagate to children | You choose it for each permission, so check it every time |
| Best scope for permissions | Folder or higher — never individual VM |
| AD group vs user account | Always AD groups for operational accounts |

---

## Related Pages

- [vSphere Security — Encryption, Identity, and VM Hardening](../vsphere-security/)
- [Cluster Services — DRS, HA, and vSAN](../cluster-services/)
- [vSphere Lifecycle Management](../vsphere-lifecycle/)
