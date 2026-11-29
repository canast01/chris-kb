---
tags:
  - netapp
  - security
description: "A checklist for securing SnapCenter accounts, networks, logs and recovery."
---
# SnapCenter — Hardening

<div class="kb-summary">
A checklist for securing SnapCenter accounts, networks, logs and recovery.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — Hardening](../../../../../assets/storage-netapp-snapcenter-security-hardening.svg)

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

---

## Hardening Checklist

### Access

- [ ] Users and groups can access only the resources they need
- [ ] You've tested the [MFA recovery plan](../authentication/#multi-factor-authentication-mfa)
- [ ] ONTAP uses [NetApp's permission list](../access-control/#ontap-permissions)
- [ ] Passwords are kept in a vault, not in scripts

### Network and certificates

- [ ] Only the computers that need them can use the [required ports](../../architecture/ports/)
- [ ] Ports used only on the same computer aren't open on the network, **including 9090**
- [ ] The server uses a trusted certificate, and certificate checks are on

### Logs and recovery

- [ ] Audit logs go to another system, and you've tested the alerts
- [ ] The repository and server backups have succeeded, and **you've tested recovery**
- [ ] Alerts cover failed, missing and unknown jobs
- [ ] You've tested restores for each important application

## Windows and IIS settings

Follow your company's security rules, and check that NetApp supports each change. Don't
change SnapCenter's web headers, TLS settings or firewall without a test and a way to undo
the change. A bad setting could stop backups.

## Audit logs

SnapCenter can send audit logs to **syslog**. Use the
[audit steps](../access-control/#audit-logging), then check that a test event arrives. With
F5, repeat the audit settings on the second server when it takes over.

Sources: [NetApp's requirements](https://docs.netapp.com/us-en/snapcenter/install/requirements-to-install-snapcenter-server.html), [audit log settings](https://docs.netapp.com/us-en/snapcenter/install/task_configure_audit_log_settings.html)
and [high availability](https://docs.netapp.com/us-en/snapcenter/install/concept_configure_snapcenter_servers_for_high_availabiity_using_f5.html)

---

## See also

- [Snapcenter — Authentication](../authentication/)
- [Snapcenter — Access Control](../access-control/)
- [Snapcenter — Encryption](../encryption/)
