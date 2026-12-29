---
tags:
  - deployment
  - linux
search:
  boost: 1.5
description: "Install MySQL 8.4 or 9.7 LTS on RHEL or Ubuntu, secure it, set the memory, open the firewall, create an app account and test it."
---
# MySQL — Initial Deployment

<div class="kb-summary">
Install MySQL on RHEL or Ubuntu, set it up safely, and prove that the app can connect.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "Choose an LTS version"
b: "Install the packages"
c: "Secure the server"
d: "Set memory and network"
e: "Create the app's account"
f: "Set up and test backups"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! note "What was checked"
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** root on a new server
- **Changes:** get approval, and check that DNS and time sync work first
- **Names:** replace anything in `<angle brackets>` with your own value

Use 9.7 LTS or 8.4 LTS, whichever your app supports. **Don't start on 8.0**, because it's out of support. See [Version history](../release-notes.md).

## Install on RHEL

1. Download the repository package for your RHEL version from [MySQL's Yum page](https://dev.mysql.com/downloads/repo/yum/), and compare its checksum with the one on the page
2. Install it, then check that only the version you want is turned on:

    ```bash
    sudo dnf install ./<downloaded_file>.rpm
    dnf repolist enabled | grep mysql
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

3. Install and start MySQL:

    ```bash
    sudo dnf install mysql-community-server
    sudo systemctl enable --now mysqld
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

4. Find the temporary `root` password:

    ```bash
    sudo grep 'temporary password' /var/log/mysqld.log
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

If RHEL's own MySQL module gets in the way, run `sudo dnf module disable mysql`. RHEL 10 doesn't use modules for this.

## Install on Ubuntu

First check which version you would get:

```bash
sudo apt update
apt policy mysql-server
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

If it isn't the version you want, add [MySQL's APT repository](https://dev.mysql.com/downloads/repo/apt/) first. Then install it:

```bash
sudo apt install mysql-server
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The service is called `mysql`, and it starts by itself.

## Secure the Server

```bash
sudo mysql_secure_installation
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Then go through [Hardening](../security/hardening.md).

## Change the Settings

The file is `/etc/my.cnf` on RHEL, and `/etc/mysql/mysql.conf.d/mysqld.cnf` on Ubuntu. This example is for a server with 16 GB of memory that only runs MySQL:

```ini
[mysqld]
bind_address = 127.0.0.1,<server_ip>
innodb_buffer_pool_size = 8G
max_connections = 200
slow_query_log = ON
long_query_time = 2
```

- Start with half of the memory for `innodb_buffer_pool_size`, and measure before you raise it
- Each connection uses extra memory
- The slow query log can contain real data, so protect it

Check the file for mistakes, then restart:

```bash
sudo mysqld --validate-config --user=mysql
sudo systemctl restart mysqld
```

```text title="Expected output"
(no output: the settings are valid)
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Open the Firewall

On RHEL, for the app's network only:

```bash
sudo firewall-cmd --permanent --add-rich-rule='rule family=ipv4 source address=10.0.1.0/24 port port=3306 protocol=tcp accept'
sudo firewall-cmd --reload
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Create the App's Account

```sql
CREATE DATABASE <database>;
CREATE USER '<user>'@'10.0.1.%' IDENTIFIED BY RANDOM PASSWORD REQUIRE SSL;
GRANT SELECT, INSERT, UPDATE, DELETE ON <database>.* TO '<user>'@'10.0.1.%';
```

MySQL shows the password **once**. Put it straight into your password store.

## Set Up Backups

Do this **before** the app goes live. Follow [Backup and restore](../operations/backup-restore.md), and test a restore.

## Verify

From the app server:

```bash
mysql --host=<host> --user=<user> --password --ssl-mode=REQUIRED -e "SELECT 1 AS ok"
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- With a certificate from your CA, use `--ssl-mode=VERIFY_IDENTITY --ssl-ca=ca.pem` instead
- MySQL starts by itself after a reboot
- A login from an address that isn't allowed is refused
- A backup finished, and a test restore worked

## See also

- [MySQL — Procedures](../operations/procedures.md)
- [MySQL — Hardening](../security/hardening.md)
- [MySQL — How it works](../architecture/how-it-works.md)
