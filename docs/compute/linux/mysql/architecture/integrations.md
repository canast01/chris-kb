---
tags:
  - architecture
  - linux
  - mysql
description: "Connect apps and tools to MySQL: drivers, TLS, ProxySQL, monitoring and backup tools."
---
# MySQL / MariaDB — Integrations

<div class="kb-summary">
How apps, proxies, monitoring and backup tools connect to MySQL.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
app: "Apps"
px: "ProxySQL or\nMySQL Router"
p: "Primary"
r: "Replica"
mon: "Monitoring"
app -> px
px -> p: "changes, and\nmost reads"
px -> r: "chosen\nreads"
p -> r: "replication"
mon -> p: "read-only\naccount"
```

## Before you begin

- Give each app its own account, with only the rights it needs. Never `root`.
- **Don't put passwords in code, in a connection URL or on the command line.** Use a secret store.

## Drivers

| Language | Driver |
|---|---|
| Java | MySQL Connector/J |
| Python | `mysql-connector-python` or `PyMySQL` |
| PHP | PDO with `pdo_mysql`, or `mysqli` |
| .NET | `MySqlConnector`, or Oracle's `MySql.Data` |
| Go | `go-sql-driver/mysql`. Set `parseTime=true` to get dates as time values |

- **Set the TLS mode yourself.** In Connector/J the default is `PREFERRED`, which connects **without** encryption if the server doesn't offer it. Use `sslMode=VERIFY_IDENTITY` to encrypt and check the server's name. Other drivers have their own names for this.
- Use a connection pool, and let it check connections before use. MySQL closes a connection after 8 idle hours by default (`wait_timeout`).
- Make the app **try again** after a failover or a deadlock.

## ProxySQL

ProxySQL sits between apps and MySQL. It shares connections and can send some reads to replicas.

!!! danger "Don't send every SELECT to the replicas"
    The simple rule "all `SELECT` to replicas" is all over the internet. ProxySQL's own guide says **do not use it in production**. A replica can be behind, so an app may not see what it just saved.

The safe way, from the same guide:

1. Send **everything** to the primary first.
2. Look at `stats_mysql_query_digest` to find the most expensive reads.
3. Ask the app's owner which of them may be a little old.
4. Add a rule for **only those** queries.

**ProxySQL doesn't choose or promote a new primary.** It watches `read_only` on each server and follows it. You, or another tool, do the failover.

## Monitoring

| Tool | How |
|---|---|
| Prometheus | `mysqld_exporter`, port 9104 by default. Limit who can reach it |
| Percona Monitoring and Management | An agent on the server, and a central PMM server |
| Datadog, Zabbix and others | Their own MySQL integration, with a read-only account |

An account for `mysqld_exporter`:

```sql
CREATE USER 'exporter'@'localhost' IDENTIFIED BY '<password>' WITH MAX_USER_CONNECTIONS 3;
GRANT PROCESS, REPLICATION CLIENT, SELECT ON *.* TO 'exporter'@'localhost';
```

This account can **read all data**, so protect its password.

Watch at least: replication delay and errors, connections, disk space, slow queries and the age of the last good backup.

## Backup tools

| Tool | Type | Know this |
|---|---|---|
| `mysqldump` | Logical | Use `--single-transaction` for InnoDB. Restores slowly |
| Percona XtraBackup | Physical | For MySQL and Percona Server. **Not for current MariaDB** |
| `mariadb-backup` | Physical | For MariaDB |
| MySQL Enterprise Backup | Physical | Needs a paid Oracle subscription |
| `mysqlbinlog` | Binary logs | Can copy them to another server all the time |

## Verify

Test from the app's own server. It asks for the password:

```bash
mysql -h db01.example.com -u app -p --ssl-mode=VERIFY_IDENTITY \
  --ssl-ca=/etc/ssl/certs/company-ca.pem -e "SHOW SESSION STATUS LIKE 'Ssl_cipher';"
```

It works when `Ssl_cipher` has a value. An empty value means no encryption.

In ProxySQL's admin interface, check where queries really go:

```sql
SELECT hostgroup, digest_text, count_star FROM stats_mysql_query_digest
ORDER BY sum_time DESC LIMIT 10;
```

Nothing here was run on a production server.

Sources: [Connector/J security settings](https://dev.mysql.com/doc/connector-j/en/connector-j-connp-props-security.html),
[ProxySQL read/write split](https://proxysql.com/documentation/proxysql-read-write-split-howto/),
[mysqld_exporter](https://github.com/prometheus/mysqld_exporter),
[Go driver](https://github.com/go-sql-driver/mysql),
[MySqlConnector](https://mysqlconnector.net/),
[mariadb-backup](https://mariadb.com/kb/en/mariabackup-overview/)

---

## See also

- [MySQL — How It Works](how-it-works.md)
- [MySQL — Design Standards](design-standards.md)
- [MySQL — Encryption](../security/encryption.md)
