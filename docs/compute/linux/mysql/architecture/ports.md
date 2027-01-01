---
tags:
  - mysql
  - database
  - linux
  - networking
  - firewall
  - ports
description: "Which firewall ports MySQL needs for apps, administrators, clusters, MySQL Router and monitoring."
---
# MySQL — Ports

<div class="kb-summary">
The ports MySQL uses, who needs them, and how to test them.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

a: "App servers"
r: "MySQL Router"
d: "MySQL servers"
o: "Other members\nof the cluster"
a -> r: "6446, 6447, 6450"
r -> d: "3306"
d <-> o: "3306"
```

Without a cluster there's no router. The app then connects straight to port 3306.

## The Ports

| Port | Who connects | What it's for |
|---|---|---|
| **3306** | App servers, administrators, replicas | Normal connections and replication |
| 33060 | Apps with the X Protocol | On by default. If nobody uses it, set `mysqlx=OFF` |
| 33062 | Administrators | A spare door when all connections are used up. **Off** until you set `admin_address` |
| 9104 | Prometheus | `mysqld_exporter`, if you installed it |

Don't open 3306 to everyone. Allow only the app servers and the administrators.

## InnoDB Cluster

| Port | Between | What it's for |
|---|---|---|
| 3306 | All members, both ways | Group Replication. New clusters use this port since 8.0.27 |
| 33061 | All members, both ways | Only for older clusters, or if you chose `XCOM` |

Which one does yours use?

```sql
SELECT @@group_replication_communication_stack, @@group_replication_local_address;
```

## MySQL Router

| Port | Goes to |
|---|---|
| 6446 | The main server: read and write |
| 6447 | The other servers: only read |
| 6450 | The router decides for each request |
| 6448 and 6449 | The same as 6446 and 6447, for the X Protocol |

Often the router runs on the app server. Then these ports don't have to go through a firewall. All ports are in [MySQL's port reference](https://dev.mysql.com/doc/mysql-port-reference/en/mysql-port-reference-tables.html).

## Verify

On the MySQL server, see what listens, and on which address:

```bash
ss -tlnp | grep mysqld
```

`127.0.0.1:3306` means that only the server itself can connect. Change `bind-address` if others need it.

From an app server:

```bash
nc -zv <mysql_server> 3306
mysql -h <mysql_server> -u <app_user> -p --ssl-mode=REQUIRED -e "SELECT CURRENT_USER(), @@version;"
```

For a cluster:

```bash
mysqlsh <admin>@<mysql_server>:3306 -- cluster status
```

## See also

- [MySQL — How It Works](how-it-works.md)
- [MySQL — Hardening](../security/hardening.md)
- [Linux — Ports](../../architecture/ports.md)
