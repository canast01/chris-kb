---
tags:
  - linux
  - security
description: "MySQL logins: caching_sha2_password, moving off mysql_native_password, password rules, dual passwords, lockouts and certificates."
---
# MySQL — Authentication

<div class="kb-summary">
How MySQL logins work, how to move off the old method, and how to change a password without downtime.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "Add a second password"
b: "Change it in every app"
q: "Does everything work?" {shape: diamond}
c: "Remove the old password"
d: "Fix the app that fails"
a -> b
b -> q
q -> c: "Yes"
q -> d: "No"
```

!!! note "What was checked"
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** a MySQL account that can manage users and settings
- **Changes:** get approval, and test on another server first. **Keep one admin session open** until you have tested a new login
- **Names:** replace anything in `<angle brackets>` with your own value

## Login Methods

| Method | Use it for |
|---|---|
| `caching_sha2_password` | Passwords. This is the default |
| `auth_socket` | Admins on the server itself, matched to the Linux user |
| `mysql_native_password` | Nothing new. It's off by default in 8.4, and **removed from 9.0** |

`caching_sha2_password` needs a TLS connection, or an extra key exchange, the first time an account logs in. Use TLS.

## Move Off the Old Method

Do this **before** you upgrade from 8.4 to 9.7, or those accounts can't log in.

1. Find the accounts:

    ```sql
    SELECT user, host FROM mysql.user WHERE plugin = 'mysql_native_password';
    ```

2. Check that each app's driver supports `caching_sha2_password`
3. Change one account at a time. It needs a new password, so plan it with the app's owner:

    ```sql
    ALTER USER '<user>'@'<host>'
      IDENTIFIED WITH caching_sha2_password BY '<new_password>';
    ```

## Change a Password without Downtime

An account can have two passwords for a while:

```sql
ALTER USER '<user>'@'<host>' IDENTIFIED BY '<new_password>' RETAIN CURRENT PASSWORD;
```

Change the password in every app. When they all work, remove the old one:

```sql
ALTER USER '<user>'@'<host>' DISCARD OLD PASSWORD;
```

You can't use this while you change to a different login method.

## Set Password Rules

```sql
INSTALL COMPONENT 'file://component_validate_password';
SET PERSIST validate_password.length = 14;
SET PERSIST validate_password.policy = 'MEDIUM';
```

If it says that the component is already installed, skip the first line. The rules only apply to new passwords.

## Lock Out Repeated Failures

```sql
ALTER USER '<user>'@'<host>' FAILED_LOGIN_ATTEMPTS 5 PASSWORD_LOCK_TIME 1;
```

This locks the account for **1 day** after 5 wrong passwords in a row. Be careful with app accounts, because someone could lock them on purpose. To unlock one, use `ACCOUNT UNLOCK`.

## Log In as an Admin on the Server

On Ubuntu, `sudo mysql` usually works without a password, because `root` uses `auth_socket`. On other systems, load the plugin first:

```sql
INSTALL PLUGIN auth_socket SONAME 'auth_socket.so';
CREATE USER '<linux_user>'@'localhost' IDENTIFIED WITH auth_socket;
```

Give it only the rights it needs. Don't change `root` until you've tested another admin account.

## Client Certificates

```sql
ALTER USER '<user>'@'<host>' REQUIRE SUBJECT '<full_certificate_subject>';
```

The subject must match exactly. The account still needs its password too.

```bash
mysql --host=<host> --user=<user> --password --ssl-mode=VERIFY_IDENTITY \
  --ssl-ca=ca.pem --ssl-cert=client-cert.pem --ssl-key=client-key.pem
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Verify

- Every app can log in
- No accounts use `mysql_native_password`
- A weak test password is refused

## See also

- [MySQL — Access control](access-control.md)
- [MySQL — Encryption](encryption.md)
- [Password management (mysql.com)](https://dev.mysql.com/doc/refman/9.7/en/password-management.html)
