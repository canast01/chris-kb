---
tags:
  - dell
  - security
description: "How to check PowerScale sign-in settings safely, and what to plan before changing them."
---
# PowerScale — Authentication

<div class="kb-summary">
How to check PowerScale sign-in settings safely, and what to plan before changing them.

*Applies to: PowerScale (Isilon) 9.x*
</div>
![PowerScale — Authentication](../../../../../assets/storage-dell-powerscale-security-authentication.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Overview

![Overview](../../../../../assets/storage-dell-powerscale-security-authentication-mermaid-svg.svg)

PowerScale OneFS supports multiple identity providers per cluster, scoped to individual access zones. Each access zone can have its own set of authentication providers, allowing different client groups to use different identity sources against the same physical cluster. Supported providers are:

| Provider | Use Case |
|---|---|
| Active Directory (AD) | Windows SMB clients; multi-protocol environments with Windows identity |
| LDAP | Unix/Linux NFS clients; non-Windows environments |
| NIS | Legacy Unix environments; combined with LDAP or AD via identity mapping |
| Local OneFS accounts | Emergency access; service accounts; small deployments |
| Kerberos | Strong authentication for NFS v4 (NFSv4 Kerberos); SMB signing and sealing |

---

!!! danger "Commands that change sign-in settings removed"
    Several old blocks mixed view-only commands with changes. They could **disconnect the cluster from Active Directory**, delete users or connections, or change user mappings, sign-in order, SMB, NFS or time settings. Some commands weren't in either Dell guide. **Don't use saved copies.** Stop automation that uses them before its next run. If one is already running, **don't stop it suddenly**. Contact the storage team and Dell support.

## Check sign-in safely

The commands below are in Dell's CLI guides for **OneFS 9.10 and 9.13**. Check the guide for your exact version, and replace the names in angle brackets. **A failed, blank or incomplete result isn't a pass.**

```bash
# Show the sign-in services, and which ones are working
isi auth status --zone=<zone>

# List access zones, then show one zone's sign-in services
isi zone zones list
isi zone zones view <zone>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

Check **every** access zone. Make sure you can see every sign-in service you expect, then have real users test sign-in and file access.

---

## Active Directory

!!! danger "Deleting an Active Directory connection affects the whole cluster"
    Dell says `isi auth ads delete` **leaves the domain** and **disrupts service** for people using it. They can no longer use that domain from the cluster. The command asks you to confirm, but `--force` skips that. It **doesn't list a `--zone` option**, so the old page was wrong to say it only removed the connection from one zone. **Never use it for that.**

    If someone used it, check every zone and test file access. **Don't rejoin the domain, delete the cluster's account or change user mappings.** Keep the logs, and contact the Active Directory team and Dell support. If people can't open their files, treat it as a service outage.

!!! danger "Don't reset the cluster's Active Directory account to fix a sign-in error"
    The old page said to use `isi auth ads update --update-password yes`. `isi auth ads update` and `isi auth ads check` aren't in either guide. **Don't try them.** If someone did, don't run the command again or reset the account. Ask the Active Directory team and Dell support to check the account, the logs and user sign-in.

```bash
# List the Active Directory connections, then show one
isi auth ads list
isi auth ads view <provider-name>

# Show one user and one group
isi auth users view '<DOMAIN>\<user>' --zone=<zone>
isi auth groups view '<DOMAIN>\<group>' --zone=<zone>

# List events, then look for sign-in problems
isi event events list
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

**Before you join, change or leave a domain:**

1. Find **every** zone, app, service and person that uses it, including SMB and NFS access.
2. Get approval from the storage, Active Directory, security and app teams, and choose a safe time.
3. Make sure an approved local administrator can sign in **without Active Directory**.
4. Record the current settings, and agree with Dell support how you'd recover.
5. Use Dell's guide for your version. **Never put passwords in commands.** Make one change at a time.
6. Afterwards, test sign-in and file access in every zone, and check the events.

---

## LDAP and NIS

```bash
# List LDAP connections, then show one
isi auth ldap list
isi auth ldap view <provider-name>

# List NIS connections, then show one
isi auth nis list
isi auth nis view <provider-name>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

!!! warning "Plan LDAP and NIS changes"
    Deleting a connection, or changing its servers or search settings, could stop people signing in or opening their files. It could also change which user or group the system finds. Follow the steps above, and don't delete a connection to clear an error.

---

## Local accounts

```bash
# List local users and groups in one zone
isi auth users list --zone=<zone> --provider=<local-provider>
isi auth groups list --zone=<zone> --provider=<local-provider>

# Show one local user
isi auth users view <user> --zone=<zone> --provider=<local-provider>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

Use the local connection's name from `isi auth status` for your zone. **Before you disable, delete or change an account,** find out what uses it. Make sure another approved administrator can sign in, and get approval. **Don't delete and recreate an account to undo a change**, because its ID and access may be different.

---

## User mapping (Windows and UNIX)

User mapping matches Windows and UNIX identities, so **a wrong mapping could give someone the wrong access, or stop them opening their files**. The old `isi auth mappings` commands, with an "s", aren't in either guide, so they were removed. The old mapping mode table wasn't checked, so it was removed too.

```bash
# Show an existing mapping. Always include --nocreate
isi auth mapping view --uid=<uid> --zone=<zone> --nocreate
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

!!! warning "Always use `--nocreate`"
    Dell says this option **stops the command creating mappings that don't exist yet**. Without it, the command may create one. If a mapping is missing, don't create, change or delete it. Contact the storage, Active Directory and LDAP teams, and Dell support.

---

## SMB, NFS and Kerberos

```bash
# Show SMB settings for the cluster, then for one zone
isi smb settings global view
isi smb settings zone view --zone=<zone>

# List the NFS exports in one zone, then show one
isi nfs exports list --zone=<zone>
isi nfs exports view <export-id> --zone=<zone>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

!!! warning "Security changes could cut off users"
    If you require SMB signing or encryption, or change Kerberos settings on an NFS export, **people and apps that don't support it could lose access**. Find everything that connects, and test a small approved group first. Keep the old settings and a tested way to restore access. Get approval before each change.

---

## Time settings

Kerberos needs the cluster, its clients and the domain controllers to have the correct time. Follow your Active Directory team's time limits.

```bash
# List the time servers
isi ntp servers list
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

This only shows which servers are set up. **It doesn't prove that the time is correct.** Check the time on every node and domain controller. Get approval before changing time servers, because a wrong time could stop people signing in.

---

## Sources and limits

- **Command names and options, and the delete warning:** *OneFS CLI Command Reference*, versions 9.10 and 9.13. The 9.13 *CLI Administration Guide* also has the delete warning.
- **Not found:** we searched the command reference and administration guide for both versions. They don't include `isi auth ads check`, `isi auth ads update`, `isi auth providers` or `isi auth mappings rules`.
- The steps and other advice are general safety guidance, not a Dell procedure. **These commands weren't run on a real system**, and other versions weren't checked.

---

## Related Reference

- [Standard LDAP Integration](../../../../../security/ldap-integration/index.md) — field reference, service account standards, TLS requirements, and connectivity testing
- [Standard SAML Configuration](../../../../../security/saml-configuration/index.md) — SP/IdP setup, Azure AD and Okta steps, attribute mapping, and security requirements

---

## See also

- [Powerscale — Access Control](../access-control/)
- [Powerscale — Hardening](../hardening/)
- [Powerscale — Encryption](../encryption/)
