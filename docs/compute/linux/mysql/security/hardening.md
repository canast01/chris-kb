---
tags:
  - linux
  - security
description: "Harden MySQL: secure installation, limit network access and accounts, safe settings, file permissions, logging and updates."
---
# MySQL — Hardening

<div class="kb-summary">
Close the common gaps in a MySQL server without locking out the people and apps that need it.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "Install the latest update"
b: "Run the secure installation tool"
c: "Limit who can reach the server"
d: "Clean up the accounts"
e: "Require TLS"
f: "Test every app"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! note "What was checked"
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** a MySQL account that can manage users and settings
- **Changes:** get approval, and test on another server first. **Keep one admin session open** until you have tested a new login
- **Names:** replace anything in `<angle brackets>` with your own value

## Run the Secure Installation Tool

```bash
sudo mysql_secure_installation
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

It can set password rules, remove accounts with no name, stop `root` from logging in over the network, and remove the test database. **Read each question.** Check that nobody uses the test database first.

## Limit Network Access

- Set `bind_address` to the address that apps use. This needs a restart
- Allow port 3306 in the firewall only from the app servers, replicas and admin computers
- Port 33060 (X Protocol) is on by default too. If nobody uses it, set `mysqlx = OFF`
- Never make MySQL reachable from the internet

## Clean Up the Accounts

Every row in this list needs a reason:

```sql
SELECT user, host, plugin, account_locked,
       super_priv, file_priv, grant_priv
FROM mysql.user
WHERE user = '' OR host = '%' OR super_priv = 'Y' OR file_priv = 'Y'
   OR (user = 'root' AND host NOT IN ('localhost', '127.0.0.1', '::1'));
```

Ask the owner before you remove one. See [Remove an account](access-control.md#remove-an-account).

## Check the Settings

```sql
SHOW VARIABLES WHERE variable_name IN
  ('local_infile', 'secure_file_priv', 'require_secure_transport',
   'general_log', 'log_error', 'bind_address');
```

| Setting | Safe value | Why |
|---|---|---|
| `local_infile` | `OFF` | Stops clients from loading their own files into MySQL |
| `secure_file_priv` | A folder, or `NULL` | An empty value lets `FILE` users write in many places |
| `require_secure_transport` | `ON` | Refuses unencrypted logins. [Check the apps first](encryption.md#require-tls) |
| `general_log` | `OFF` | It records every query, and the data in them |

## Protect the Files

```bash
sudo stat -c '%a %U:%G %n' /var/lib/mysql
ps -o user= -C mysqld
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Everything in the data folder should belong to `mysql`, and other users shouldn't be able to read it. MySQL should run as `mysql`, **not as root**. Files with passwords in them need mode `600`.

## Record Who Does What

- The error log shows failed logins if you set `log_error_verbosity = 3`
- MySQL's own audit log needs a paid edition. Percona Server has a free one
- Audit plugins for MariaDB aren't made for MySQL, so don't load them
- Send the logs to another server, so an attacker can't delete them

## Stay Up to Date

Install updates for your LTS version soon after they come out, because they include security fixes. **MySQL 8.0 is out of support.** See [Install and upgrade](../operations/install-upgrade.md).

The [CIS MySQL Benchmarks](https://www.cisecurity.org/benchmark/oracle_mysql) have a longer list. Use the one for your version.

## Verify

- Every app, replica and backup still works
- `root` can't log in from another computer
- A login without TLS is refused

## See also

- [MySQL — Authentication](authentication.md)
- [MySQL — Access control](access-control.md)
- [MySQL — Encryption](encryption.md)
