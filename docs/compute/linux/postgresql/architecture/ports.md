---
tags:
  - postgresql
  - database
  - linux
  - networking
  - firewall
  - ports
description: "Which firewall ports PostgreSQL needs for apps, replicas, PgBouncer, Patroni, etcd and monitoring."
---
# PostgreSQL — Ports

<div class="kb-summary">
The ports PostgreSQL uses, who needs them, and how to test them.

*Applies to: PostgreSQL 15 to 19 on Linux*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

a: "App servers"
h: "HAProxy"
p: "Primary"
r: "Replica"
e: "etcd: who\nis the primary?"
a -> h: "5000"
h -> p: "5432"
r -> p: "5432"
p -> e: "2379"
r -> e: "2379"
```

This picture shows a cluster with Patroni. With one server, you only need port 5432.

## The Ports

| Port | Who connects | What it's for |
|---|---|---|
| **5432** | App servers, administrators, replicas | Normal connections and replication |
| 6432 | App servers | PgBouncer, if you use it |
| 9187 | Prometheus | `postgres_exporter`, if you installed it |

A replica connects **to the primary**. After a failover the roles change, so open 5432 in both directions.

## Patroni

| Port | Between | What it's for |
|---|---|---|
| 8008 | HAProxy and the other members to Patroni | Asks who is the primary |
| 2379 | Patroni to etcd | Stores who is the primary |
| 2380 | Between the etcd servers | etcd keeps itself in sync |
| 5000 | App servers to HAProxy | Goes to the primary |
| 5001 | App servers to HAProxy | Goes to the replicas |

5000 and 5001 are only the usual choice from Patroni's examples. Look in your `haproxy.cfg`.

!!! warning "Protect 8008 and 2379"
    Whoever reaches etcd can change which server is the primary. With Patroni's port, they can restart a server. Allow only the cluster itself and HAProxy, and turn on passwords and TLS for both.

## Two Locks, Not One

An open firewall isn't enough. PostgreSQL has its own two settings:

| Setting | File | What it does |
|---|---|---|
| `listen_addresses` | `postgresql.conf` | On which address it listens. The default is only `localhost`. Needs a restart |
| A line for each client | `pg_hba.conf` | Who may log in, from where, and how. Needs a reload |

## Verify

On the server:

```bash
ss -tlnp | grep -E '5432|6432|8008|2379'
```

From an app server:

```bash
pg_isready -h <server> -p 5432
psql "host=<server> dbname=<database> user=<user> sslmode=require" -c "SELECT version();"
```

| Answer | Meaning |
|---|---|
| `accepting connections` | Firewall and address are fine |
| `no response` | A firewall drops it |
| `no pg_hba.conf entry for host` | The network is fine. A line in `pg_hba.conf` is missing |

For a cluster, and for the replicas:

```bash
patronictl -c /etc/patroni/patroni.yml list
psql -c "SELECT client_addr, state, sync_state FROM pg_stat_replication;"
```

## See also

- [PostgreSQL — How It Works](how-it-works.md)
- [PostgreSQL — Hardening](../security/hardening.md)
- [Linux — Ports](../../architecture/ports.md)
