---
tags:
  - linux
  - security
description: "PostgreSQL encryption: TLS for connections, encrypted disks, encrypted pgBackRest backups, and the limits of pgcrypto."
---
# PostgreSQL — Encryption

<div class="kb-summary">
Encrypt PostgreSQL connections, disks and backups, and know what each one does and does not protect.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: right
a: "App"
b: "PostgreSQL"
c: "Encrypted disk"
d: "Encrypted backup"
a -> b: "TLS"
b -> c
b -> d
```

!!! note "What was checked"
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** a role that can manage roles and settings
- **Changes:** get approval, and test on another server first. **Keep one `psql` session open** while you change login rules, so you can undo a mistake
- **Names:** replace anything in `<angle brackets>` with your own value

## Turn On TLS

PostgreSQL doesn't create a certificate for you. Some Linux packages, such as Ubuntu's, set up a self-signed one.

1. Get a certificate from your CA. The name in it must be the one that clients connect to
2. Put the certificate and key where the `postgres` account can read them. Only that account should be able to read the key:

    ```bash
    sudo chown postgres:postgres <data_folder>/server.key
    sudo chmod 600 <data_folder>/server.key
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

3. Change the settings:

    ```ini
    ssl = on
    ssl_cert_file = 'server.crt'
    ssl_key_file = 'server.key'
    ssl_min_protocol_version = 'TLSv1.2'
    ```

4. Load them with `SELECT pg_reload_conf();`, then **read the server log**. If a file is wrong, PostgreSQL keeps using the old settings

## Make Everyone Use It

See who isn't using TLS yet:

```sql
SELECT a.usename, a.application_name, a.client_addr, s.ssl, s.version
FROM pg_stat_ssl s JOIN pg_stat_activity a USING (pid)
WHERE a.client_addr IS NOT NULL AND NOT s.ssl;
```

When the list stays empty, change `host` rules to `hostssl`. See [Change the rules safely](authentication.md#change-the-rules-safely).

Tell clients to use `sslmode=verify-full`. With `require` alone, the traffic is encrypted, but the client may not check that it's the right server.

## Watch the Expiry Date

```bash
openssl s_client -starttls postgres -connect <host>:5432 </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -enddate
```

```text title="Expected output"
subject=CN = db.example.com
notAfter=Jun 30 12:00:00 2027 GMT
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

A new certificate only needs a reload, not a restart.

## Data on Disk

Community PostgreSQL has no built-in encryption for its data files. Use an encrypted disk, such as LUKS or an encrypted cloud volume. That protects a stolen disk. It **doesn't** protect against someone who can log in to the running server.

## Backups

pgBackRest can encrypt backups and archived WAL files. Set this **before** you create the stanza, because you can't add it to an existing repository:

```ini
[global]
repo1-cipher-type=aes-256-cbc
repo1-cipher-pass=<long_random_passphrase>
```

**If you lose the passphrase, you lose the backups.** Keep a copy somewhere safe, away from the server. Also make sure that only the pgBackRest account can read this file.

Files from `pg_dump` and `pg_basebackup` aren't encrypted, so put them on encrypted storage.

## Encrypt One Column

The `pgcrypto` extension can encrypt single values, but the key and the plain data **pass through the server**. An administrator could see them, and the key can end up in the logs. For very sensitive data, encrypt it in the app before it's sent.

For passwords, don't encrypt. Hash them, in the app or with `pgcrypto`'s `crypt()` and `gen_salt('bf')`.

## Verify

- `SHOW ssl;` returns `on`
- A client with `sslmode=verify-full` connects
- `SELECT ssl, version FROM pg_stat_ssl WHERE pid = pg_backend_pid();` shows `t` for that client
- A test restore of an encrypted backup worked with your saved passphrase

## See also

- [PostgreSQL — Authentication](authentication.md)
- [PostgreSQL — Hardening](hardening.md)
- [Encryption options (postgresql.org)](https://www.postgresql.org/docs/current/encryption-options.html)
