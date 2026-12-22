---
tags:
  - netbackup
  - security
---
# NetBackup — Authentication

```bash
# Show the NetBackup CA certificate details
nbcertcmd -listCACertDetails

# Re-issue this host's NetBackup host ID certificate (if expired or lost)
nbcertcmd -getCertificate -server <primary_server> -force

# Show this host's certificate details, including expiry
nbcertcmd -listCertDetails
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v119989639-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `nbcertcmd: command not found` | Use the full path `/usr/openv/netbackup/bin/nbcertcmd`. |
    | `Error: Unable to connect to master server <master_server>` | Verify the master server hostname/IP is correct, the NetBackup daemons are running, and network connectivity exists on port 1556 (PBX) and 443. |
    | Host already has a valid certificate | `-force` replaces an existing certificate; omit it unless you intend to replace the certificate (use `nbcertcmd -renewCertificate` to renew). |

```bash
# On each NetBackup host: configure the external certificate paths first
# (see the NetBackup Security and Encryption Guide), then enroll with the primary server
nbcertcmd -enrollCertificate -server <primary_server>
# Verify the external certificate details
nbcertcmd -listCertDetails -ECA
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v119989639-172138819 and https://docs.cohesity.com/docs/netbackup/11.2.0.1/21733320-173772184-0
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "User / Service" as USR
participant "NetBackup" as SVC
participant "Identity Provider\n(LDAP / OIDC / AD)" as IDP
participant "Token / Session Store" as TOKEN

USR -> SVC: Authentication request
SVC -> IDP: Validate credentials
IDP --> SVC: Identity confirmed
SVC -> TOKEN: Issue session token
TOKEN --> SVC: Token granted
SVC --> USR: Access allowed

@enduml
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Netbackup — Access Control](../access-control/)
- [Netbackup — Hardening](../hardening/)
- [Netbackup — Encryption](../encryption/)
