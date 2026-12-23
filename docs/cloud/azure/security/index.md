---
tags:
  - azure
  - security
description: "Azure security: the ten most important steps in the right order, who is responsible for what, and what to do first after an attack."
---
# Azure — Security

<div class="kb-summary">
Most attacks on Azure use stolen accounts and open doors, not clever tricks. So accounts come first, then open ports, then everything else.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

a: "1. Accounts\nMFA, few admins"
n: "2. Doors\nno open ports"
d: "3. Data\nkeys, backup"
l: "4. Watch\nlogs, alerts"

a -> n -> d -> l
```

## The ten most important steps

| # | Step | Page |
|---|---|---|
| 1 | Two factors for everybody, passkeys for admins | [Authentication](authentication/index.md) |
| 2 | Two emergency accounts, tested | [Authentication](authentication/index.md) |
| 3 | Few owners, admin rights only when needed | [Access Control](access-control/index.md) |
| 4 | No SSH or RDP from the internet | [Hardening](hardening/index.md) |
| 5 | Programs without passwords: managed identities | [Access Control](access-control/index.md) |
| 6 | Passwords that are still needed belong in Key Vault | [Secrets](secrets/index.md) |
| 7 | Storage and databases not reachable from the internet | [Private Link](private-link/index.md) |
| 8 | Backups that an attacker can't delete | [Vault](../backup-dr/recovery-services-vault/index.md) |
| 9 | Keep logs longer than 90 days | [Activity Log](../monitoring/activity-log/index.md) |
| 10 | Defender for Cloud on, and somebody reads the alerts | [Defender for Cloud](defender-for-cloud/index.md) |

## Who is responsible?

| | Microsoft | You |
|---|---|---|
| Buildings, hardware, hypervisor | ✔ | |
| Operating system of a VM | | ✔ |
| Operating system of App Service, SQL Database | ✔ | |
| Accounts, rights, data, settings | | ✔ always |

## An attack?

1. Turn off the account **and** end its sessions:

```bash
az ad user update --id <user> --account-enabled false
az rest --method post --url 'https://graph.microsoft.com/v1.0/users/<user>/revokeSignInSessions'
```

2. Cut off affected VMs from the network. **Don't delete them**, and take a snapshot of the disks. You need them as evidence.
3. In the activity log: what did the account create? Look for new users, app secrets, rights and VMs.
4. Change all secrets that the account could read.
5. Inform the data protection officer. In the EU, there may be only 72 hours to report.
6. Open a support request with severity A.

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="authentication/">
  <strong>Authentication</strong>
  <span>Entra ID, SSO, MFA, Conditional Access, and PIM.</span>
</a>

<a class="kb-card" href="access-control/">
  <strong>Access Control</strong>
  <span>Azure RBAC, management group policies, and service principals.</span>
</a>

<a class="kb-card" href="encryption/">
  <strong>Encryption</strong>
  <span>Key Vault, customer-managed keys, data-at-rest, and Private Link.</span>
</a>

<a class="kb-card" href="hardening/"><strong>Hardening</strong><span>Defender for Cloud, Secure Score, NSG hardening, and security baselines.</span></a>
<a class="kb-card" href="key-vault/"><strong>Key Vault</strong><span>Key Vault architecture, key/secret/certificate management, RBAC, and soft delete.</span></a>
<a class="kb-card" href="keys/"><strong>Keys</strong><span>Key types, RSA/EC key operations, rotation, and key version management in Key Vault.</span></a>
<a class="kb-card" href="secrets/"><strong>Secrets</strong><span>Secret management, versioning, access policies, and rotation workflows.</span></a>
<a class="kb-card" href="certificates/"><strong>Certificates</strong><span>Certificate lifecycle, issuers, auto-rotation, and import/export procedures.</span></a>
<a class="kb-card" href="secure-score/"><strong>Secure Score</strong><span>Defender for Cloud secure score — tracking, improving recommendations, and exemptions.</span></a>
<a class="kb-card" href="private-link/"><strong>Private Link</strong><span>Private Endpoints for PaaS services, DNS configuration, and NSG integration.</span></a>
<a class="kb-card" href="tls-validation/"><strong>TLS Validation</strong><span>Enforcing TLS 1.2+ on storage accounts, App Gateway, APIM, and App Service.</span></a>
<a class="kb-card" href="defender-for-cloud/"><strong>Defender for Cloud</strong><span>CSPM posture management, workload protection plans, and alert triage.</span></a>

</div>

## Sources

- [Security in Azure](https://learn.microsoft.com/azure/security/fundamentals/overview)
- [Shared responsibility](https://learn.microsoft.com/azure/security/fundamentals/shared-responsibility)
- [Attack on an account: what to do](https://learn.microsoft.com/entra/identity/users/users-revoke-access)

## See also

- [Azure Identity](../identity/index.md)
- [Azure Monitoring](../monitoring/index.md)
