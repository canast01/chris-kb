---
tags:
  - linux
  - security
description: "PostgreSQL authentication — pg_hba.conf methods (scram-sha-256, md5, peer, ldap, cert), password management, and SSL client certificate auth."
---
# PostgreSQL — Authentication

<div class="kb-summary">
PostgreSQL authentication — pg_hba.conf methods (scram-sha-256, md5, peer, ldap, cert), password management, and SSL client certificate auth.

*Applies to: RHEL / Ubuntu LTS*
</div>
![PostgreSQL — Authentication](../../../../assets/compute-linux-postgresql-security-authentication.svg)

## Before you begin

- **Access:** root or sudo-capable account on target hosts
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Authentication Methods

| Method | Notes |
|---|---|
| `scram-sha-256` | Modern standard; use this for all remote connections (PostgreSQL 10+) |
| `md5` | Deprecated in PostgreSQL 18 and due to be removed; move to `scram-sha-256` |
| `peer` | Unix socket only; authenticates by OS username; use for `postgres` superuser |
| `ident` | Like peer but for TCP; requires ident server; rarely used |
| `ldap` | Delegates to LDAP/AD; password checked against directory |
| `cert` | Client presents TLS certificate; `CN` must match role name |
| `trust` | No password — only for local development; never production |
| `reject` | Explicit deny |

## pg_hba.conf Configuration

```text
# /etc/postgresql/16/main/pg_hba.conf

# Local (socket): postgres via peer; all others via scram
local   all   postgres                   peer
local   all   all                        scram-sha-256

# Remote: scram for app subnet; reject everything else
host    app_prod   appuser   10.0.1.0/24   scram-sha-256
host    all        all       0.0.0.0/0     reject
```

After editing: `sudo systemctl reload postgresql-16`
Or from psql: `SELECT pg_reload_conf();`

## Password Management

```sql
-- Set / change password
ALTER USER appuser WITH ENCRYPTED PASSWORD 'NewPass1!';

-- Expire password (force reset on next login)
ALTER USER appuser VALID UNTIL '2026-12-31';

-- Check password expiry
SELECT usename, valuntil FROM pg_user;
```

## SSL Client Certificate Auth

```text
# pg_hba.conf
hostssl  app_prod  certuser  10.0.1.0/24  cert  clientcert=verify-full
```

```bash
# Connect with client cert
psql "host=db.example.com dbname=app_prod user=certuser \
  sslcert=/etc/ssl/client.crt \
  sslkey=/etc/ssl/client.key \
  sslrootcert=/etc/ssl/ca.crt \
  sslmode=verify-full"
```


```text title="Expected output"
psql (14.8 (Debian 14.8-1.pgdg110+1))
SSL connection (protocol: TLSv1.3, cipher: ECDHE-RSA-AES256-GCM-SHA384, compression: off)
Type "help" for help.

app_prod=> SELECT version();
                                                     version
────────────────────────────────────────────────────────────────────────────────
 PostgreSQL 14.8 on x86_64-pc-linux-gnu, compiled by gcc (Debian 11.2.0-19) 11.2.0
(1 row)

app_prod=> \q
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `FATAL: certificate verify failed` | Ensure the sslrootcert path points to the correct CA certificate that signed the server's certificate. |
    | `FATAL: permission denied for file "/etc/ssl/client.key"` | Change the client key file permissions to 600 with `chmod 600 /etc/ssl/client.key`. |
    | `FATAL: could not open file "/etc/ssl/client.crt": No such file or directory` | Verify all certificate file paths are correct and the files exist on the system. |
## LDAP Authentication

```text
# pg_hba.conf
host  all  all  10.0.1.0/24  ldap  ldapserver=ldap.example.com  ldapbasedn="dc=example,dc=com"  ldapsearchattribute=sAMAccountName
```

---

## See also

- [Postgresql — Access Control](../access-control/)
- [Postgresql — Hardening](../hardening/)
- [Postgresql — Encryption](../encryption/)
