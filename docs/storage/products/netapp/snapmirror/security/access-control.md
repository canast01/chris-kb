---
tags:
  - netapp
  - security
description: "How to limit and review who can change SnapMirror relationships."
---
# SnapMirror — Access Control

<div class="kb-summary">
How to limit and review who can change SnapMirror relationships.

*Applies to: SnapMirror*
</div>
![SnapMirror — Access Control](../../../../../assets/storage-netapp-snapmirror-security-access-control.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

---

## RBAC

Give DR administrators their own accounts. Limit who can run `break`, `resync`, `restore`,
`delete`, `release`, `initialize`, `abort` and `quiesce`. Any of these can affect data or
protection.

This example adds read access to three commands. Create a **new** role, and check that its
other access is set to `none`. Don't delete an existing role to fix a name conflict,
because other accounts may use it.

```bash
security login role create -role snapmirror-monitor -cmddirname "snapmirror show" -access readonly
security login role create -role snapmirror-monitor -cmddirname "snapmirror show-history" -access readonly
security login role create -role snapmirror-monitor -cmddirname "snapmirror list-destinations" -access readonly
security login role show -role snapmirror-monitor
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/security-login-role-create.html
```

Test the role with a separate account. Make sure it **can't** change a relationship. This
example is for the command line, so check REST API access separately. See
[ONTAP Access Control](../../../ontap/security/access-control/).

## Destination Volume Protection

A DP volume is read-only to clients, but administrators can still break, overwrite or
delete it. Replication can also copy deletions and damage, so keep a separate backup.

## Audit Logging

Event logs don't show everything an administrator does. Send ONTAP's audit logs to a
separate system, using the steps in
[ONTAP Access Control](../../../ontap/security/access-control/#audit-logging).

---

## See also

- [Snapmirror — Authentication](../authentication/)
- [Snapmirror — Hardening](../hardening/)
- [Snapmirror — Encryption](../encryption/)
