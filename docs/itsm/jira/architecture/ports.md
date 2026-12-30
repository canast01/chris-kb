---
tags:
  - jira
  - architecture
  - ports
description: "Network ports for Jira Data Center: web, load balancer, cluster cache, database, mail and directory, and which ones must stay closed."
---
# Jira — Ports and Network Requirements

<div class="kb-summary">
Which ports Jira Data Center needs, and which ones must stay closed.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
u: "People"
lb: "Load balancer"
j: "Jira nodes"
db: "Database"
x: "Mail, directory,\nMarketplace"
u -> lb: "443"
lb -> j: "8080"
j -> db: "5432"
j -> x
j <-> j: "40001, 40011"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## In

| Port | From | To | For |
|---|---|---|---|
| 443 | People, scripts | Load balancer | Jira with HTTPS |
| 8080 | Load balancer only | Jira nodes | Jira itself |
| 8005 | Only the node itself | Jira node | Stops Tomcat. Keep it closed |

## Between the Nodes

| Port | For |
|---|---|
| 40001 | Cache messages (`ehcache.listener.port`) |
| 40011 | Cache objects (`ehcache.object.port`) |

!!! danger "Only the Jira nodes may reach these"
    Someone who reaches them may be able to take over Jira. If a firewall blocks them **between** the nodes, the nodes show different data.

You can change both ports in `cluster.properties`.

## Out

| Port | To | For |
|---|---|---|
| 5432, 3306, 1433 or 1521 | Database | PostgreSQL, MySQL, SQL Server or Oracle |
| 2049 | File server | Shared home on NFS 4 |
| 25, 465 or 587 | Mail server | Notifications |
| 636 | Directory | LDAP with TLS. Port 389 sends passwords without protection, unless you use StartTLS |
| 443 | Marketplace, webhooks, sign-in service | Apps and connections |
| 9200 | OpenSearch | Only if you use it |

## Verify

From a Jira node:

```bash
nc -zv <database> 5432
nc -zv <other_node> 40001
nc -zv <other_node> 40011
nc -zv <mail_server> 587
```

From a computer that is **not** a Jira node, this must fail:

```bash
nc -zv -w 5 <jira_node> 40001
```

Sources: [ports](https://support.atlassian.com/atlassian-knowledge-base/kb/ports-used-by-atlassian-data-center-applications/), [cluster settings](https://confluence.atlassian.com/adminjiraserver/installing-jira-data-center-938846870.html).

## See also

- [How It Works](how-it-works/index.md)
- [Hardening](../security/hardening/index.md)
