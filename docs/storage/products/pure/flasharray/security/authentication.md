---
description: "FlashArray authentication: pureds directory services, roles, API tokens and REST 2.x login, from Everpure's public documentation and REST spec."
tags:
  - pure
  - security

---
# FlashArray — Authentication

<div class="kb-summary">
FlashArray authentication from Everpure's public documents: local users and API tokens, directory services with pureds (LDAPS, bind user, roles mapped to groups), and REST 2.x sessions that exchange an api-token for an x-auth-token; OAuth 2.0 token exchange for API clients.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Before you begin

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "User or script"
n_d: "Directory (pureds)\nor local user"
n_t: "API token"
n_s: "REST session\nx-auth-token"
n_u -> n_d
n_d -> n_t
n_t -> n_s
```

- Use LDAPS and verify the server certificate. Use a dedicated bind account with read-only rights.
- Earlier versions of this page used a directory-service command that doesn't exist, and sent the raw
  API token as `x-auth-token`. They've been replaced.

## Directory Services (pureds)

```bash
pureds setattr management --uri ldaps://ad01.example.local --base-dn DC=example,DC=local --bind-user ldapreader --bind-password --ca-certificate
pureds role setattr array_admin --group pureadmin --group-base OU=PureGroups
pureds role setattr readonly --group purereadonly --group-base OU=PureGroups
pureds enable --checkpeer
pureds test
```

```text title="What to look for"
--bind-password and --ca-certificate prompt for their values, so the password isn't in the command.
pureds test should report the directory reachable and the bind successful. Roles: readonly, ops_admin,
storage_admin, array_admin. The older --array-admin-group style options are deprecated.
```

## REST API 2.x Session

```bash
read -rs PURE_API_TOKEN
curl -s -D - -o /dev/null --cacert array-ca.pem -X POST -H "api-token: $PURE_API_TOKEN" https://fa01.example.local/api/2.59/login | grep -i x-auth-token
```

```text title="What to look for"
The response header x-auth-token holds the session token. Send it as x-auth-token on later calls, and
end the session with POST /api/2.59/logout. API clients can use OAuth 2.0 token exchange at /oauth2/1.0/token.
```

Sources: [Directory Services on FlashArray](https://support.everpuredata.com/r/directory-services-on-flasharray/flasharrayside-configuration-using-the-cli),
FlashArray REST API 2.59/2.60 specification.

## Verify

- A directory user logs in with the expected role, and the REST session returns data

---

## See also

- [FlashArray — Access Control](../access-control/)
- [FlashArray — Hardening](../hardening/)
- [FlashArray — Encryption](../encryption/)
