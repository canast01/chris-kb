---
tags:
  - dell
  - security
description: "RecoverPoint users, roles and permissions, and how to limit who can start a failover."
---
# RecoverPoint — Access Control

<div class="kb-summary">
Which users and permissions RecoverPoint has, and how to limit who can start a failover.

*Applies to: RecoverPoint 4.1 and 5.1 guides*
</div>

!!! warning "Check your exact product and version"
    There are two products: **RecoverPoint** (classic, with appliances called RPAs) and **RecoverPoint for VMs** (RP4VMs, with virtual appliances). Their steps differ. This page uses copies of the vendor's guides, **some of them old**. Nothing here was run on a real system.

```d2
direction: right
u: "Person"
r: "Role: a set of permissions"
g: "Only the groups they need"
v: "View"
f: "Failover"
u -> r
r -> g
g -> v: "Most people"
g -> f: "Very few people"
```

## Before you begin

- **Access:** use your own account, with only the rights you need
- **Guide:** have Dell's guide for your **exact** product and version
- **Approval:** get change approval before you change anything
- **Records:** have an approved list of clusters, groups, copies, journals and owners

## Built-in users

| User | Use | Can it be removed? |
|---|---|---|
| `admin` | Almost everything **except** managing users | Yes |
| `security-admin` | Users, roles, LDAP and the security level | Yes |
| `boxmgmt` | The Installation Manager menu on an RPA | **No** |
| `SE` | **Dell Support only** | **No** |

!!! danger "The first passwords are public"
    They're printed in the vendor's guides. **Change every one on every cluster before you use it**, and store them in your password vault.

## Permissions

A **role** is a named set of permissions. You can limit a user to certain groups.

| Permission | What it allows | Risk |
|---|---|---|
| **View** | Look at the system | Low |
| **Data Transfer** | Turn image access on and off, and undo writes to a copy | **High** |
| **Target Image** | Turn image access on and off, and carry on updating the copy | **High** |
| **Failover** | Change which copy is production | **Very high** |
| **Group Configuration** | Create, change and **remove** groups | **Very high** |
| **Splitter Configuration** | Add, remove and attach splitters | **Very high** |
| **Storage Management** | Manage arrays and create journals | High |
| **System Configuration** | Alerts, SNMP, syslog and licenses | Medium |
| **Upgrade** | Install software and replace RPAs | **Very high** |
| **Security** | Users, roles, LDAP and the security level | **Very high** |

## Suggested roles

| Role | Permissions | Who |
|---|---|---|
| Watcher | View | Service desk and monitoring |
| Recovery tester | View, Target Image. **Only their groups** | App teams |
| Storage admin | View, Group Configuration, Storage Management, System Configuration | Storage team |
| Recovery lead | View, Data Transfer, Failover | A few trained people |
| Security admin | Security | Security team, **not** the storage team |

Test each role before you rely on it. Someone who can fail over **must be able to sign in during a disaster**, even if LDAP is down.

## Check the roles

```bash
ssh <cluster-mgmt-ip> -l admin   # or your own CLI user; the prompt is "RPA cluster>"
get_roles
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`add_role`, `modify_role` and `remove_role` **change** access and need the Security permission. Read the CLI guide first.

## Review every three months

1. List every user, their role and their groups
2. Ask each group's owner to confirm the list
3. Remove people who have left or changed jobs
4. Check that nobody shares an account
5. Test the emergency account, and change its password afterwards

## Verify

- No built-in user has its first password
- A watcher **can't** start image access
- A tester can't see or change other groups
- Changes to users reach your log server

## See also

- [Authentication](authentication.md)
- [Hardening](hardening.md)
- [Encryption](encryption.md)
