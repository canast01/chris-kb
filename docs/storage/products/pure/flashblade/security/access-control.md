---
description: "FlashBlade access control: roles, policies, tokens, audit and S3 access, from Everpure's REST specification."
tags:
  - pure
  - security

---
# FlashBlade — Access Control

<div class="kb-summary">
FlashBlade access control: management roles mapped to directory groups, management access policies, API tokens per admin, and audit records; S3 access uses object store accounts, users, access keys and access policies.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Before you begin

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```mermaid
flowchart LR
    G["Groups"] --> R["Roles, management<br/>access policies"] --> A["Admins, tokens"]
    S3["S3 users"] --> K["Access keys,<br/>policies"]
```

- Earlier versions of this page used an admin-creation command that doesn't exist.

## Controls

| Area | REST resource |
|---|---|
| Admin roles | `/directory-services/roles`, `/management-access-policies` |
| API tokens | `/admins/api-tokens` |
| Audit | `/audits` |
| S3 tenancy | `/object-store-accounts`, `/object-store-users`, `/object-store-access-keys` |
| S3 permissions | `/object-store-access-policies`, `/buckets/bucket-access-policies` |

```bash
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" "https://fb01.example.local/api/2.31/admins/api-tokens" | jq '.items[] | {admin: .admin.name, expires: .api_token.expires_at}'
```

```text title="What to look for"
Each admin with a token and its expiry. Remove tokens that aren't needed.
```

## Verify

- Roles and tokens match who needs access

---

## See also

- [FlashBlade — Authentication](../authentication/)
- [FlashBlade — Hardening](../hardening/)
- [FlashBlade — Encryption](../encryption/)
