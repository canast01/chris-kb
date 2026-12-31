---
tags:
  - sql-server
  - windows-server
  - compute
  - networking
  - firewall
  - ports
  - database
description: "Firewall ports for SQL Server: default and named instances, availability groups, failover clusters, SSIS and mail."
---
# SQL Server — Ports and Network Requirements

<div class="kb-summary">
The firewall ports for SQL Server clients, availability groups, failover clusters and related services.

*Applies to: SQL Server 2019 / 2022 / 2025 on Windows*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
app: "Apps and\nadmin tools"
br: "SQL Server\nBrowser"
p: "Primary replica"
s: "Secondary replica"
app -> br: "UDP 1434:\nwhich port?"
app -> p: "TCP 1433 or\nyour port"
p -> s: "endpoint port,\noften 5022"
```

## Before you begin

- **Find the real ports first.** Only 1433 for a default instance is a default. Named instances and availability groups use ports that someone chose, or that change.
- Allow SQL Server only from the app servers, admin workstations and backup or monitoring servers that need it.

## Clients to SQL Server

| What | Port | Notes |
|---|---|---|
| Default instance | 1433 TCP | |
| Named instance | A **dynamic** TCP port | It can change when SQL Server starts. **Give it a fixed port** before you write a firewall rule |
| SQL Server Browser | 1434 **UDP** | Tells clients the port of a named instance. Not needed if clients connect to the port directly |
| Availability group listener | The port you chose | If it isn't 1433, clients must add the port to the connection string |
| Dedicated admin connection | 1434 **TCP** for a default instance | For emergencies. **Remote use is off by default.** For a named instance, look in the error log |

Management Studio, backup and monitoring tools use the same instance port.

## Availability groups

| Between | Port | Notes |
|---|---|---|
| All replicas, both directions | The database mirroring endpoint's TCP port | **There's no fixed default.** Examples and wizards use 5022 |

Each instance has one such endpoint for all its availability groups. **Clients don't use it.** The secondary replicas also need the [cluster ports](#failover-cluster-nodes) if the group runs on a Windows failover cluster.

## Failover cluster nodes

| Port | Protocol | Used for |
|---|---|---|
| 3343 | **UDP** | Cluster traffic between nodes |
| 3343 | TCP | When a node joins |
| 445 | TCP | When a node joins, and for cluster validation |
| 135 and 49152–65535 | TCP | RPC |
| 137 | UDP | Cluster administration |
| 5985 | TCP | When you set up a cloud witness |
| Ping (ICMP) | | When a node joins, and for cluster validation |

## Other SQL Server services

| Service | Port | Notes |
|---|---|---|
| Integration Services (SSIS) | 135 TCP, then dynamic RPC | Only to connect to the service **from another computer** |
| Analysis Services | 2383 TCP | A named instance also uses 2382 TCP |
| Reporting Services | 80 or 443 TCP | |
| Service Broker | Often 4022 TCP | No fixed default |
| Distributed transactions (MS DTC) | 135 TCP, then dynamic RPC | |
| Replication | The instance port | Sharing the snapshot folder also needs 445 TCP |
| Database Mail | Your mail server's port | Often 25 or 587 TCP, **outbound** |

## Verify

Ask SQL Server which ports it uses:

```sql
-- the port of your own connection (NULL if you didn't connect over TCP)
SELECT local_tcp_port FROM sys.dm_exec_connections WHERE session_id = @@SPID;

-- endpoints, including the one for availability groups
SELECT name, type_desc, port, state_desc FROM sys.tcp_endpoints;

-- listener ports
SELECT dns_name, port FROM sys.availability_group_listeners;
```

Then test from the computer that needs the connection:

```powershell
Test-NetConnection -ComputerName sql01.example.com -Port 1433
Test-NetConnection -ComputerName sql02.example.com -Port 5022   # replica to replica, use your port
```

`Test-NetConnection` can't test UDP 1434. If a named instance works with `server,port` but not with `server\instance`, check the Browser service and UDP 1434.

On an availability group, check that the replicas are healthy:

```sql
SELECT ar.replica_server_name, rs.role_desc, rs.connected_state_desc, rs.synchronization_health_desc
FROM sys.dm_hadr_availability_replica_states AS rs
JOIN sys.availability_replicas AS ar ON ar.replica_id = rs.replica_id;
```

It works when every replica shows `CONNECTED` and `HEALTHY`. Run it on the **primary**, because a secondary shows only itself.

Nothing here was run on a real SQL Server.

Sources: [SQL Server firewall ports](https://learn.microsoft.com/en-us/sql/sql-server/install/configure-the-windows-firewall-to-allow-sql-server-access),
[the mirroring endpoint](https://learn.microsoft.com/en-us/sql/database-engine/database-mirroring/the-database-mirroring-endpoint-sql-server),
[listener ports](https://learn.microsoft.com/en-us/sql/database-engine/availability-groups/windows/listeners-client-connectivity-application-failover),
[cluster ports](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/service-overview-and-network-port-requirements)

---

## See also

- [SQL Server — How It Works](how-it-works.md)
- [SQL Server — Common Issues](../troubleshooting/common-issues.md)
- [Windows Server — Ports](../../architecture/ports.md)
- [Active Directory — Ports](../../active-directory/architecture/ports.md)
