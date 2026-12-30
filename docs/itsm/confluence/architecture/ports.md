---
tags:
  - confluence
  - architecture
  - ports
description: "Network ports for Confluence Data Center: web, Synchrony, Hazelcast cluster ports, database, mail and directory, and which must stay closed."
---
# Confluence — Ports and Network Requirements

<div class="kb-summary">
Which ports Confluence Data Center needs, and which ones must stay closed.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
u: "People"
lb: "Load balancer"
c: "Confluence nodes"
db: "Database"
x: "Mail, directory,\nMarketplace"
u -> lb: "443"
lb -> c: "8090"
c -> db: "5432"
c -> x
c <-> c: "5801"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## In

| Port | From | To | For |
|---|---|---|---|
| 443 | People, scripts | Load balancer | Confluence with HTTPS |
| 8090 | Load balancer only | Confluence nodes | Confluence itself |
| 8091 | Load balancer only, or nobody | Confluence nodes | Synchrony. Normally Confluence passes this traffic on, and 8091 can stay closed |

## Between the Nodes

| Port | For | Setting |
|---|---|---|
| **5801** TCP | Hazelcast of Confluence | `confluence.cluster.hazelcast.listenPort` |
| 5701 TCP | Hazelcast of Synchrony | `cluster.listen.port` |
| 25500 TCP | A Synchrony cluster | |
| 54327 UDP | Finding other nodes by multicast | |

!!! danger "Only the nodes may reach these ports"
    Atlassian says that only cluster nodes may connect to them. Use a firewall or a separate network.

The old page named 5701 for the Confluence cluster. That port belongs to Synchrony. Confluence uses **5801**.

## Out

| Port | To | For |
|---|---|---|
| 5432, 3306, 1433 or 1521 | Database | PostgreSQL, MySQL, SQL Server or Oracle |
| 2049 | File server | Shared home on NFS 4 |
| 25, 465 or 587 | Mail server | Notifications |
| 636 | Directory | LDAP with TLS. Port 389 sends passwords without protection, unless you use StartTLS |
| 443 | Marketplace, webhooks, sign-in service, Jira | Apps and connections |
| 9200 | OpenSearch | Only if you use it |

## Verify

From a Confluence node:

```bash
nc -zv <database> 5432
nc -zv <other_node> 5801
nc -zv <mail_server> 587
```

From a computer that is **not** a Confluence node, this must fail:

```bash
nc -zv -w 5 <confluence_node> 5801
```

Sources: [ports](https://confluence.atlassian.com/kb/ports-used-by-atlassian-data-center-applications-960136309.html), [cluster setup](https://confluence.atlassian.com/doc/set-up-a-confluence-data-center-cluster-982322030.html).

## See also

- [How It Works](how-it-works/index.md)
- [Hardening](../security/hardening/index.md)
