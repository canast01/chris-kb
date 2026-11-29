---
tags:
  - netapp
  - security
description: "How to manage SnapCenter roles, ONTAP permissions and audit logs."
---
# SnapCenter — Access Control

<div class="kb-summary">
How to manage SnapCenter roles, ONTAP permissions and audit logs.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — Access Control](../../../../../assets/storage-netapp-snapcenter-security-access-control.svg)

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

---

## RBAC

NetApp lists four built-in roles: **SnapCenter Admin**, **App Backup and Clone Admin**,
**Backup and Clone Viewer** and **Infrastructure Admin**. Check what each role can do in
your version. Give groups access to only the hosts, resource groups and storage they need.

!!! warning "Don't rely on our old restore-only role"
    NetApp says a custom role must include **all SnapCenterAdmin permissions**, or it
    won't be able to do everything. This means a custom role may have far more access
    than you expect. Ask NetApp before you use one to limit access.

`Add-SmRole` isn't in NetApp's command reference. Source:
[roles and users](https://docs.netapp.com/us-en/snapcenter/get-started/rbac-snapcenter.html)

## ONTAP permissions

Don't use the old role: it gave full access to whole groups of commands, and **may not
include everything SnapCenter needs**. Use NetApp's full list for your setup:

- [Cluster role](https://docs.netapp.com/us-en/snapcenter/install/task_create_an_ontap_cluster_role_with_minimum_privileges.html)
- [SVM role](https://docs.netapp.com/us-en/snapcenter/install/create-svm-roles-minimum-privileges.html), if you don't want to use `vsadmin`

Check the list for your version. **Don't delete an existing role or user to fix a name
conflict**, because backups may depend on it. Test backups and restores before you switch
accounts.

## Audit Logging

Audit logs use signed records to help detect changes. Go to **Settings > Global Settings >
Audit log Settings** to schedule checks and send logs to **syslog**. If you use UDP, some
connection errors won't be reported. Use `Get-SmAuditSettings` to see the settings, and
`Start-SmAuditIntegrityCheck` to start a check. `Get-SmAuditLog` isn't in NetApp's command
reference.

Source: [audit log settings](https://docs.netapp.com/us-en/snapcenter/install/task_configure_audit_log_settings.html)

---

## See also

- [Snapcenter — Authentication](../authentication/)
- [Snapcenter — Hardening](../hardening/)
- [Snapcenter — Encryption](../encryption/)
