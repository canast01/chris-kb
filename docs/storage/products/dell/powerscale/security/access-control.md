---
tags:
  - dell
  - security
description: "Roles, permissions, and least privilege access for Dell PowerScale."
---
# PowerScale — Access Control

<div class="kb-summary">
Roles, permissions, and least privilege access for Dell PowerScale.

*Applies to: PowerScale (Isilon) 9.x*
</div>
![PowerScale — Access Control](../../../../../assets/storage-dell-powerscale-security-access-control.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## RBAC

PowerScale uses role-based administration for cluster management:

| Role | Permissions |
|---|---|
| `SystemAdmin` | Full cluster administration including security, users, and hardware |
| `AuditAdmin` | Read access to all audit logs and events; cannot change configuration |
| `BackupAdmin` | Permission to read all files for backup purposes (NDMP/snapshot) regardless of file ACLs |
| `VMwareAdmin` | Access to VMware-related cluster functions (vVols, VAAI) |
| `SecurityAdmin` | Manage authentication providers, zones, and user role assignments |
| `ISI_PRIV_AUTH` | Privilege to manage authentication configuration (AD, LDAP, NIS) |
| `ISI_PRIV_SNAPSHOT` | Privilege to create and manage SnapshotIQ policies |
| `ISI_PRIV_SYNCIQ` | Privilege to manage SyncIQ replication policies |

Create custom roles and assign specific privileges:
```bash
isi auth roles create --name ReadOnlyMonitor --description "Read-only cluster monitoring"
isi auth roles modify ReadOnlyMonitor --add-priv ISI_PRIV_LOGIN_CONSOLE
isi auth roles modify ReadOnlyMonitor --add-priv ISI_PRIV_STATISTICS
isi auth roles modify ReadOnlyMonitor --add-user <username>
```


```text title="Expected output"
Created role 'ReadOnlyMonitor'
Modified role 'ReadOnlyMonitor'
Modified role 'ReadOnlyMonitor'
Modified role 'ReadOnlyMonitor'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Role 'ReadOnlyMonitor' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `Error: Invalid privilege 'ISI_PRIV_STATISTICS'` | Verify the correct privilege name with `isi auth privileges list` and use the exact case-sensitive name. |
    | `Error: User '<username>' does not exist` | Create the user first with `isi auth users create --name <username>` or use an existing username from `isi auth users list`. |
## Access Zones

Access zones partition the cluster into separate namespaces — each with its own NFS exports, SMB shares, and authentication providers:


!!! danger "Commands that change access zones removed"
    The old block listed zones, then created one and changed its sign-in services. A wrong zone change could stop people signing in or opening their files. If someone used the old block, check every zone, its sign-in services, shares, exports and file access. **Don't delete or recreate a zone to undo it.** Keep the logs, and contact Dell support.

    Before a zone change, find everything that uses the zone. Then get approval from the storage, Active Directory, network and app teams, and have a tested way to recover. Use Dell's guide for your version. This is general safety guidance.

```bash
# List access zones, then show one
isi zone zones list
isi zone zones view <zone>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

## Audit Logging

```bash
# Enable protocol audit logging (NFS, SMB events)
isi audit settings global modify --auditing-enabled true

# View audit configuration
isi audit settings global view

# Set syslog forwarding for audit events
isi audit settings global modify \
  --cee-server-uri http://siem.example.com:12228/cee

# View recent audit log entries (protocol access events)
isi audit log view
```


```text title="Expected output"
Auditing is now enabled.
Auditing is now enabled.

Auditing is now enabled.

Audit Log Entries:
ID          Timestamp                Protocol  User        Action      Resource            Status
1847392     2024-01-15T14:32:18Z    NFS       root        READ        /ifs/data/file.txt  Success
1847393     2024-01-15T14:32:22Z    SMB       domain\jsmith WRITE      \\share\docs\report.docx Success
1847394     2024-01-15T14:32:45Z    NFS       nfsuser     MKDIR       /ifs/archive/2024   Success
1847395     2024-01-15T14:33:01Z    SMB       domain\admin DELETE      \\share\temp\old.zip Success
1847396     2024-01-15T14:33:18Z    NFS       root        SETATTR     /ifs/data           Success
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid URI format for cee-server-uri` | Verify the SIEM server URI is reachable and uses the correct format (http/https with valid hostname and port). |
    | `Error: Auditing cannot be enabled: insufficient cluster quorum` | Ensure all nodes in the cluster are online and healthy before enabling audit logging. |
- Audit events cover: file open, read, write, delete, rename, permission change, and authentication events.
- Forward to a syslog receiver or a Dell Common Event Enabler (CEE) API endpoint for SIEM integration.
- Retain audit logs for a minimum of 12 months; 24 months for regulated environments.

## Compliance Notes

| Framework | Relevant Control | PowerScale Capability |
|---|---|---|
| PCI-DSS | Requirement 3 (data at rest encryption) | SED-based AES-256 encryption |
| PCI-DSS | Requirement 10 (audit logging) | Protocol and admin audit logging via CEE |
| HIPAA | §164.312 (access control) | Access zones, RBAC, and per-share ACLs |
| GDPR | Article 32 (security of processing) | Encryption in transit (SMB3, SyncIQ TLS) and at rest (SED) |
| ISO 27001 | A.9 (access control) | RBAC roles, AD/LDAP integration, root squash on NFS |

---

## See also

- [Powerscale — Authentication](../authentication/)
- [Powerscale — Hardening](../hardening/)
- [Powerscale — Encryption](../encryption/)
