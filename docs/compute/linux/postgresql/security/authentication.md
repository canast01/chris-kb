---
tags:
  - linux
  - security
description: "PostgreSQL logins: how pg_hba.conf rules are matched, SCRAM passwords, moving off MD5, LDAP over TLS and client certificates."
---
# PostgreSQL — Authentication

<div class="kb-summary">
How PostgreSQL decides who can log in, and how to change the rules without locking yourself out.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "Someone connects"
b: "Read the rules from the top"
q: "Does this rule match?" {shape: diamond}
c: "Use only this rule"
d: "Try the next rule"
e: "No rule left: refused"
a -> b
b -> q
q -> c: "Yes"
q -> d: "No"
d -> e: "At the end"
```

!!! note "What was checked"
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** a role that can manage roles and settings
- **Changes:** get approval, and test on another server first. **Keep one `psql` session open** while you change login rules, so you can undo a mistake
- **Names:** replace anything in `<angle brackets>` with your own value

## How the Rules Work

The rules are in `pg_hba.conf`. PostgreSQL reads them **from the top and uses the first one that matches**. If that login fails, it doesn't try the next rule. If nothing matches, access is refused.

Find the file:

```sql
SHOW hba_file;
```

## Login Methods

| Method | Use it for |
|---|---|
| `scram-sha-256` | Passwords. This is the normal choice |
| `peer` | Local logins on the server, matched to the Linux user |
| `cert` | Apps with their own TLS certificate |
| `ldap` | Passwords checked by a directory, over TLS only |
| `gss` | Kerberos, including Active Directory |
| `oauth` (18 and later) | An OAuth 2.0 login service |
| `md5` | Nothing new. It's deprecated and will be removed |
| `trust` | **Never on a real server.** It asks for no password |

## Example Rules

```text
# TYPE   DATABASE    USER      ADDRESS        METHOD
local    all         postgres                 peer
local    all         all                      scram-sha-256
hostssl  <database>  <role>    10.0.1.0/24    scram-sha-256
```

- `hostssl` only accepts encrypted connections. `host` accepts both kinds
- You don't need a "reject everything" rule at the end, because no match already means no access
- **Never put a broad `reject` rule above the rules you need.** It blocks everyone it matches

## Change the Rules Safely

1. Copy the file first
2. Make the change
3. Look for mistakes. This reads the file as it is now on disk, before it's used:

    ```sql
    SELECT line_number, error FROM pg_hba_file_rules WHERE error IS NOT NULL;
    ```

4. If no rows come back, load it with `SELECT pg_reload_conf();`
5. **Test a new login before you close your session**

## Passwords

- Set them with `\password <role>` in `psql`, so they aren't saved in the history or the server log
- `VALID UNTIL` makes a password **stop working** on that date. It doesn't ask the person to choose a new one, and doesn't affect other login methods

```sql
SELECT rolname, rolvaliduntil FROM pg_roles WHERE rolcanlogin ORDER BY rolvaliduntil;
```

## Move from MD5 to SCRAM

1. Check that every app's driver supports SCRAM
2. Set `password_encryption = 'scram-sha-256'`. It's already the default from version 14
3. Find the roles that still use MD5. Only a superuser can run this:

    ```sql
    SELECT rolname FROM pg_authid WHERE rolpassword LIKE 'md5%';
    ```

4. Set a new password for each of them
5. When the list is empty, change `md5` to `scram-sha-256` in `pg_hba.conf`

While you do this, an `md5` rule still works for roles that already have a SCRAM password.

## Client Certificates

```text
hostssl  <database>  <role>  10.0.1.0/24  cert
```

The name (CN) in the certificate must match the role. `ssl_ca_file` must point to the CA that signed it. The client should check the server too:

```bash
psql "host=<host> dbname=<database> user=<role> sslmode=verify-full \
  sslcert=client.crt sslkey=client.key sslrootcert=ca.crt"
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## LDAP

```text
hostssl  all  all  10.0.1.0/24  ldap  ldapserver=<ldap_server> ldaptls=1 ldapbasedn="dc=example,dc=com" ldapsearchattribute=sAMAccountName ldapbinddn="<bind_account>" ldapbindpasswd="<password>"
```

- `ldaptls=1` encrypts the link to the directory, and `hostssl` encrypts the link from the client. **You need both**, because the password crosses each one
- The bind password is stored in this file, so use an account that can only search
- LDAP only checks the password. The role must already exist in PostgreSQL

## Verify

- A new login works for each kind of user
- A login from an address that isn't allowed is refused
- The MD5 query returns no rows

## See also

- [PostgreSQL — Access control](access-control.md)
- [PostgreSQL — Encryption](encryption.md)
- [pg_hba.conf (postgresql.org)](https://www.postgresql.org/docs/current/auth-pg-hba-conf.html)
