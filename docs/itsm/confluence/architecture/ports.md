---
tags:
  - confluence
  - itsm
  - atlassian
  - networking
  - firewall
  - ports
description: "Firewall port reference for Confluence (Data Center, self-hosted). Covers web UI, Synchrony (collaborative editing), cluster, database, and SMTP."
---
# Confluence — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for Confluence (Data Center, self-hosted). Covers web UI, Synchrony (collaborative editing), cluster, database, and SMTP.

*Applies to: Confluence Data Center 8.x*
</div>
![Confluence — Ports and Network Requirements](../../../assets/itsm-confluence-architecture-ports.svg)

## Inbound — Client Access

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 443 | TCP | All users | HTTPS — Confluence web UI and REST API (via reverse proxy) |
| 8090 | TCP | Internal clients | Confluence direct port (Tomcat) |
| 8091 | TCP | Users | Synchrony — collaborative editing websocket |

## Confluence Data Center Cluster

| Port | Protocol | Between | Purpose |
|---|---|---|---|
| 5701 | TCP | Confluence nodes | Hazelcast cluster (node membership and cache) |
| 25500 | TCP | Confluence nodes | Synchrony cluster communication |
| 5701 | UDP | Confluence nodes | Hazelcast multicast discovery |

## Confluence to Database

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 5432 | TCP | PostgreSQL | Confluence database (recommended) |
| 1433 | TCP | SQL Server | Confluence database (MSSQL) |

## Confluence Outbound Services

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 25 | TCP | SMTP relay | Email notifications |
| 443 | TCP | Marketplace, license server | Plugin/add-on downloads and licensing |
| 636/389 | TCP | Active Directory / LDAP | User directory |
| 88 | TCP/UDP | Active Directory | Kerberos SSO |

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Users | Load balancer / Confluence | 443 | Web UI — Synchrony websocket also via 443 with proxy |
| Confluence nodes | Confluence nodes | 5701, 25500 | Cluster and Synchrony |
| Confluence | PostgreSQL / SQL | 5432 or 1433 | Database |
| Confluence | SMTP relay | 25 | Email |

## Verify

```bash
# Uses the system's trusted CAs. Never skip the certificate check with -k
# From user — test Confluence web
curl -s -o /dev/null -w "%{http_code}" https://<confluence-host>/

# From Confluence node — test DB
nc -zv <postgres-host> 5432

# From second node — test Hazelcast
nc -zv <peer-confluence-node> 5701

# From second node — test Synchrony
nc -zv <peer-confluence-node> 25500
```


```text title="Expected output"
200
Connection to confluence-db-01.internal 5432 port [tcp/postgresql] succeeded!
Connection to confluence-node-02.internal 5701 port [hazelcast] succeeded!
Connection to confluence-node-02.internal 25500 port [tcp/*] succeeded!
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `nc: connect to <postgres-host> port 5432 (tcp) failed: Connection refused` | Verify PostgreSQL is running on the target host with `systemctl status postgresql` and check that the port is not blocked by firewall rules. |
    | `nc: connect to <peer-confluence-node> port 5701 (tcp) failed: No route to host` | Confirm network connectivity between nodes and verify Hazelcast is bound to `0.0.0.0` (not `localhost`) in `confluence.cfg.xml`. |
## See also

- [Confluence — Architecture](../how-it-works/)
- [Jira — Ports](../../jira/architecture/ports.md)
