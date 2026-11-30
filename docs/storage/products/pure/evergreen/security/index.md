---
tags:
  - pure
  - security
description: "Pure Storage Evergreen Security reference covering Hardening Checklist, RBAC, Encryption, Audit Logging, Subscription Security."
---
# Pure Storage Evergreen Security

<div class="kb-summary">
Pure Storage Evergreen Security reference covering Hardening Checklist, RBAC, Encryption, Audit Logging, Subscription Security.

*Applies to: Evergreen*
</div>

Evergreen Security Controls

```d2
direction: down

external: External / Untrusted {shape: rectangle}
hardening_checklist: "Hardening Checklist" {shape: rectangle}
rbac: "RBAC" {shape: rectangle}
encryption: "Encryption" {shape: rectangle}
audit_logging: "Audit Logging" {shape: rectangle}
subscription_security: "Subscription Security" {shape: rectangle}
core: "Evergreen Core" {shape: hexagon}

external -> hardening_checklist: traffic in
hardening_checklist -> rbac
rbac -> encryption
encryption -> audit_logging
audit_logging -> subscription_security
subscription_security -> core: secured path
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Hardening Checklist

- Enforce TLS 1.2 or higher for all management access (GUI, REST API); confirm HTTP redirect is disabled
- Disable unused host protocols — if the array serves only iSCSI hosts, disable FC initiator support in the Purity configuration
- Rotate API tokens for all service accounts on a defined schedule (90 days recommended); revoke immediately on staff departure
- Disable or remove unused local accounts; all operational access should use named accounts or SAML/SSO integration where supported
- Restrict management network access to a dedicated out-of-band management VLAN; do not expose the management interface on the data network
- Enable SafeMode for protection groups on all Tier-1 production arrays — SafeMode requires a second-factor confirmation from Pure Support before snapshots can be destroyed, protecting against ransomware
- Confirm Pure1 phonehome is active — phonehome enables proactive monitoring and is required for the security patch delivery model under Evergreen
- Review local user accounts quarterly and remove any accounts no longer associated with active staff or service accounts

## RBAC

Purity//FA uses built-in role-based access control. All user access should be assigned the minimum role required for the task.

| Role | Permissions | Use Case |
|---|---|---|
| `array_admin` | Full access: system configuration, user management, protocol, and hardware settings | Array administrators; restrict to named individuals only |
| `storage_admin` | Manage volumes, hosts, protection groups, and snapshots; cannot modify system or user configuration | Storage operations team; backup and automation service accounts |
| `ops_admin` | Read access plus alert acknowledgement; cannot modify configuration | Operations centre staff; monitoring tools |
| `readonly` | Read-only view of all configuration and status | Auditors, capacity planners, CMDB integrations |

Configure SSO/SAML integration to map IdP groups to Purity roles. This enforces MFA through the IdP, enables central access revocation, and provides a consolidated audit trail.

```bash
# List all local user accounts and assigned roles
pureuser list

# List API tokens
pureuser apitoken list
```


```text title="Expected output"
Name                          Role
admin                         Administrator
pureuser_backup               Storage Administrator
monitoring_svc                Operator
readonly_audit                Read-Only
service_account_01            Storage Administrator

Name                          User                          Created
token_prod_backup_001         pureuser_backup               2024-01-15T09:23:47Z
token_monitoring_02           monitoring_svc                2024-01-10T14:56:12Z
token_audit_readonly_001      readonly_audit                2024-01-08T11:32:45Z
token_api_integration_03      service_account_01            2024-01-12T16:18:33Z
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: You do not have permission to run this command` | Verify your user account has Administrator or Operator role by checking `pureuser list` output. |
    | `Error: Connection refused to management interface` | Ensure the Pure Storage array management IP is reachable and the CLI session is properly authenticated with `pureadmin login`. |
## Encryption

**Data at Rest**

All data written to FlashArray DirectFlash Modules is encrypted using XTS-AES-256. Encryption is always on and cannot be disabled. Drive retirement and replacement trigger cryptographic erasure by destroying the per-drive encryption key — no physical destruction is required for data sanitisation.

**Data in Flight**

All management plane traffic (GUI, REST API) uses TLS 1.2 or higher. Host data plane encryption depends on protocol:

- **NVMe/TCP** — IPsec can be applied at the network layer for in-flight encryption
- **iSCSI** — CHAP authentication is configurable; transport-layer encryption is handled at the network level (IPsec/MACsec)
- **FC / NVMe-FC** — encryption at the SAN fabric layer (MACsec on FC switches) if required

**Key Management Options**

| Option | Description |
|---|---|
| Internal key management | Default; encryption keys managed within the array; no external dependency |
| External KMIP | Integrate with an external Key Management Interoperability Protocol (KMIP) server (e.g., Thales, HashiCorp Vault) for centralised key management and separation of duties |

Configure KMIP integration via **Settings > Security > Key Management** in the Purity GUI.

## Audit Logging

Purity//FA records an audit log entry for every administrative action — GUI, CLI, or REST API — including username, source IP, timestamp, and the specific operation performed.

Forward audit logs to a SIEM or centralised syslog server:

```bash
# Add a syslog destination (UDP)
purearray syslog add --uri udp://siem:514

# Add a syslog destination (TLS-encrypted)
purearray syslog add --uri tls://siem:6514

# List configured syslog destinations
purearray syslog list
```


```text title="Expected output"
Syslog destination added: udp://siem:514
Syslog destination added: tls://siem:6514
Name                    URI                     Status      Last Event
udp-siem-514            udp://siem:514          Connected   2024-01-15T09:42:31Z
tls-siem-6514           tls://siem:6514         Connected   2024-01-15T09:42:28Z
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Syslog destination already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |
    | `Error: Connection failed to siem:514 - Name or service not known` | Verify the SIEM hostname resolves and is reachable from the array with `nslookup siem` and `ping siem`. |
    | `Error: TLS certificate validation failed for tls://siem:6514` | Import the SIEM's CA certificate to the array using `purearray certificate import --file ca.pem --type syslog-ca`. |
Ensure logs are forwarded off-array. An attacker with array admin access could not modify forwarded syslog entries, but could clear the local audit log. Off-array log retention is essential for forensic integrity.

## Subscription Security

Under the Evergreen subscription model, Pure manages several security functions that would otherwise fall to the customer:

- **Hardware firmware** — Pure manages and applies drive and controller firmware updates as part of Purity software upgrades; customers do not need to track or apply firmware independently
- **Security patches** — Purity OS security patches are delivered through standard Purity software upgrades; the Evergreen subscription includes all software upgrades, so staying on a current Purity version is the primary security posture control
- **Controller refresh** — the Ever Modern refresh replaces controller hardware before it reaches end of vendor support, eliminating the security risk of running unsupported hardware
- **Phonehome monitoring** — Pure1 continuously monitors array health and can detect anomalous behaviour (unexpected snapshot deletion, alert spikes) that may indicate a security incident

---

Review the Pure Security Advisories page (https://support.purestorage.com/) regularly and apply Purity upgrades promptly when a security advisory is issued.
