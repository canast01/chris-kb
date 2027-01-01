---
description: "FlashBlade authentication: directory services, roles, API tokens and REST login, from Everpure's REST specification."
tags:
  - pure
  - security

---
# FlashBlade — Authentication

<div class="kb-summary">
FlashBlade authentication: directory services for management users (roles mapped to groups), API tokens, and REST sessions that send an api-token header to /api/login and use the returned x-auth-token; file users come from Active Directory or LDAP.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Before you begin

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "Admin or script"
n_d: "Directory or\nlocal user"
n_t: "API token"
n_s: "x-auth-token\nsession"
n_u -> n_d
n_d -> n_t
n_t -> n_s
```

- Use LDAPS and a read-only bind account.
- Earlier versions of this page used a login command that doesn't exist and a wrong REST path; the
  file systems path is `/file-systems`.

## REST Session

```bash
read -rs PURE_API_TOKEN
curl -s -D - -o /dev/null --cacert fb-ca.pem -X POST -H "api-token: $PURE_API_TOKEN" https://fb01.example.local/api/login | grep -i x-auth-token
```

```text title="What to look for"
The x-auth-token header holds the session token. Use it for calls such as GET /api/2.31/file-systems.
```

## Directory Services

Management login uses `/directory-services` and roles mapped to groups (`/directory-services/roles`);
test with `/directory-services/test`. Active Directory membership for SMB uses `/active-directory`.

## Verify

- Directory users log in with the expected role

---

## See also

- [FlashBlade — Access Control](../access-control/)
- [FlashBlade — Hardening](../hardening/)
- [FlashBlade — Encryption](../encryption/)
