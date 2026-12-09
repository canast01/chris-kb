---
tags:
  - dell
  - security
description: "Dell PowerMax access control: symauth roles and storage-group-scoped rules, masking views for host access, and symacl limits on PowerMaxOS 10, from Dell's SE 10.5 guide."
---
# PowerMax — Access Control

<div class="kb-summary">
Access control on Dell PowerMax: Solutions Enabler's predefined roles (Monitor, StorageAdmin, SecurityAdmin, Auditor, LocalRep, RemoteRep and others), rules scoped to the array or to storage groups, host access through masking views, and the note that Symmetrix ACLs aren't supported on PowerMaxOS 10.

*Applies to: PowerMax 2500 / 8500*
</div>

![PowerMax — Access Control](../../../../../assets/storage-dell-powermax-security-access-control.svg)

## Before you begin

<!-- b1-pm2 -->
Facts come from Dell's **Solutions Enabler 10.5 Array Controls and Management CLI User Guide**. Changing rules needs
the SecurityAdmin or Admin role, and an approved change.

## Roles

Roles are predefined and can't be changed. From the guide:

| Role | Can do |
|---|---|
| None | Nothing |
| Monitor | Read-only operations (not the audit log) |
| PerfMonitor | Monitor, plus setting performance alerts and thresholds in Unisphere |
| StorageAdmin | All management operations, including changing storage groups |
| SecurityAdmin | Security operations (`symaudit`, `symacl`, `symauth`), plus Auditor rights |
| Auditor | View security settings and read the audit log; the minimum role for the audit log |
| LocalRep | Local replication, such as SnapVX |
| RemoteRep | Remote replication, such as SRDF |
| DeviceManage | Control and configuration operations on devices |
| MainframeAdmin | Mainframe operations (PowerMaxOS 10.1 or later) |
| Admin | Everything, including security |

LocalRep, RemoteRep and DeviceManage can be limited to one or more **storage groups**, using simple wildcards such as
`*` and `?` in the group name. A user's rights are the combination of every rule that applies to them and their groups.

```text
symauth -sid <SymmID> list -roles
symauth -sid <SymmID> list -users -by_user
```

## Host Access

Hosts reach devices through **masking views** (storage group, port group and initiator group):

```text
symaccess -sid <SymmID> list view
symaccess -sid <SymmID> show view <MvName> -detail
symaccess -sid <SymmID> list no_assignments
```

## Symmetrix ACLs (symacl)

The guide notes that **Symmetrix ACLs aren't supported on arrays running PowerMaxOS 10 (6079) and higher**: apart from
`symacl -unique`, `symacl` commands against those arrays fail. On older arrays, `symacl -sid <SymmID> list -accgroup`
lists access groups.

## Good Practice

- Give people the smallest role that does the job; use Monitor for read-only staff
- Scope replication roles to the storage groups they need
- Review the rules after staff changes, and read the audit log with an Auditor account

## Verify

- `symauth -sid <SymmID> list -users -by_user` matches the people who should have access
- Masking views contain only the initiators that should see each storage group

---

## See also

- [Powermax — Authentication](../authentication/)
- [Powermax — Hardening](../hardening/)
- [Powermax — Encryption](../encryption/)
