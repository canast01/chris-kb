---
tags:
  - deployment
  - linux
search:
  boost: 1.5
description: "Install PostgreSQL on RHEL or Ubuntu, set the memory and login rules, open the firewall, create an app database and test it."
---
# PostgreSQL — Initial Deployment

<div class="kb-summary">
Install PostgreSQL on RHEL or Ubuntu, set it up safely, and prove that the app can connect.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "Choose a supported version"
b: "Install the packages"
c: "Set memory and network"
d: "Set the login rules"
e: "Create the app's database"
f: "Set up and test backups"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! note "What was checked"
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** root on a new server
- **Changes:** get approval, and check that DNS and time sync work first
- **Names:** replace anything in `<angle brackets>` with your own value

The examples use version 18. Check which versions your app supports, then see [Version history](../release-notes.md).

## Install on RHEL

For RHEL 9 or a compatible system:

```bash
sudo dnf install -y https://download.postgresql.org/pub/repos/yum/reporpms/EL-9-x86_64/pgdg-redhat-repo-latest.noarch.rpm
sudo dnf -qy module disable postgresql
sudo dnf install -y postgresql18-server postgresql18-contrib
sudo /usr/pgsql-18/bin/postgresql-18-setup initdb
sudo systemctl enable --now postgresql-18
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

For another release or processor, get the commands from [postgresql.org](https://www.postgresql.org/download/linux/redhat/).

## Install on Ubuntu

```bash
sudo apt install -y postgresql-common
sudo /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh
sudo apt install -y postgresql-18
pg_lsclusters
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The package creates and starts the server for you.

## Change the Settings

Find the file with `sudo -u postgres psql -c "SHOW config_file;"`. This example is for a server with 16 GB of memory that only runs PostgreSQL:

```ini
listen_addresses = 'localhost,<server_ip>'
max_connections = 100
shared_buffers = 4GB
effective_cache_size = 12GB
password_encryption = 'scram-sha-256'
```

- `shared_buffers` starts at 25% of memory
- `effective_cache_size` doesn't use any memory. It tells PostgreSQL how much cache to expect
- Be careful with `work_mem`. **One query can use it several times**, so a large value can use up all the memory

Restart PostgreSQL to use these settings:

```bash
sudo systemctl restart postgresql-18
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

On Ubuntu, the service is `postgresql@18-main`.

## Set the Login Rules

Add one rule for the app in `pg_hba.conf`:

```text
hostssl  <database>  <app_role>  10.0.1.0/24  scram-sha-256
```

`hostssl` needs a certificate, so [turn on TLS](../security/encryption.md#turn-on-tls) first. Remove any broad `host` rules that you don't need. Then [load the rules safely](../security/authentication.md#change-the-rules-safely).

## Open the Firewall

On RHEL, for the app's network only:

```bash
sudo firewall-cmd --permanent --add-rich-rule='rule family=ipv4 source address=10.0.1.0/24 port port=5432 protocol=tcp accept'
sudo firewall-cmd --reload
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Create the App's Database

Run this in `sudo -u postgres psql`:

```sql
CREATE ROLE <app_role> LOGIN;
CREATE DATABASE <database> OWNER <app_role>;
REVOKE CONNECT, TEMPORARY ON DATABASE <database> FROM PUBLIC;
```

Then set the password with `\password <app_role>`. For tighter rights, use one role that owns the tables and another for the app. See [Access control](../security/access-control.md).

## Set Up Backups

Do this **before** the app goes live. Follow [Backup and restore](../operations/backup-restore.md), and test a restore.

## Verify

From the app server:

```bash
psql "host=<host> dbname=<database> user=<app_role> sslmode=verify-full sslrootcert=ca.crt" -c "SELECT 1 AS ok;"
```

```text title="Expected output"
 ok
----
  1
(1 row)
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- PostgreSQL starts by itself after a reboot
- A login from an address that isn't allowed is refused
- A backup finished, and a test restore worked

## See also

- [PostgreSQL — Procedures](../operations/procedures.md)
- [PostgreSQL — Hardening](../security/hardening.md)
- [PostgreSQL — How it works](../architecture/how-it-works.md)
