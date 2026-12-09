---
tags:
  - dell
  - security
description: "Dell PowerScale OneFS access control: integrated RBAC roles, custom roles, role membership and auditing, with isi commands from Dell's OneFS 9.13 guides."
---
# PowerScale — Access Control

<div class="kb-summary">
Role-based access control on PowerScale (OneFS 9.13): the integrated roles (SecurityAdmin, SystemAdmin, AuditAdmin, BackupAdmin, VMwareAdmin), custom roles, and auditing, with isi commands from Dell's OneFS guides.

*Applies to: PowerScale (Isilon) 9.x*
</div>

![PowerScale — Access Control](../../../../../assets/storage-dell-powerscale-security-access-control.svg)

## Before you begin

<!-- b1-ps -->
Facts and commands come from Dell's **PowerScale OneFS 9.13 CLI Administration Guide** and **Command Reference**.
Nothing was run on a real cluster. Role changes affect what people can do on the cluster: use an approved change.

## Integrated Roles

Dell's guide lists these integrated administrative roles. You can add users and groups to them, but you can't change
their privileges:

| Role | Use |
|---|---|
| SecurityAdmin | Security settings, including roles and authentication |
| SystemAdmin | Cluster administration |
| AuditAdmin | Read-only view of the configuration |
| BackupAdmin | Backup and restore of files |
| VMwareAdmin | VMware integrations |

There's also BasicUserRole for APEX File Storage Services users. Check what each role allows on your version with
`isi auth roles view <role>`.

## Check Roles and Members

```text
isi auth roles list
isi auth roles view <role>
isi auth roles members list <role>
isi auth roles privileges list
```

## Add a User to a Role

```text
isi auth roles modify <role> --add-user <user>
```

Give each person the smallest role that does the job, and use named accounts rather than shared ones. For anything
narrower than the integrated roles, create a custom role with `isi auth roles create` and add privileges to it.

## Auditing

OneFS can audit configuration changes and protocol access, and send them to syslog or CEE servers:

```text
isi audit settings global view
```

Options on `isi audit settings global modify` include `--config-auditing-enabled`, `--protocol-auditing-enabled`,
`--audited-zones` and `--config-syslog-servers`. See Dell's guide before turning on protocol auditing: it can produce
a lot of data.

## Verify

- Every role member is a current, named person or approved service account
- Configuration auditing is on and reaches your log server

---

## See also

- [Powerscale — Authentication](../authentication/)
- [Powerscale — Hardening](../hardening/)
- [Powerscale — Encryption](../encryption/)
