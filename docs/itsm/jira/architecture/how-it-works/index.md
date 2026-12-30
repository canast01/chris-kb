---
tags:
  - jira
  - architecture
description: "How Jira Data Center works: nodes, load balancer, database, shared home and search index, and what happens when one part fails."
---
# Jira — How It Works

<div class="kb-summary">
The parts of Jira Data Center, and what happens when one of them fails.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: down
u: "People"
lb: "Load balancer"
n1: "Node 1\nown search index"
n2: "Node 2\nown search index"
db: "Database\ntickets and settings"
sh: "Shared home\nattachments and apps"
u -> lb
lb -> n1
lb -> n2
n1 <-> n2: "cache updates"
n1 -> db
n2 -> db
n1 -> sh
n2 -> sh
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Three Kinds of Jira

| Kind | Who runs it | State |
|---|---|---|
| **Cloud** | Atlassian | Atlassian updates it. You can't reach its database or files |
| **Data Center** | You | **Ends on March 28, 2029.** After that it's read-only. See [Release Notes](../../release-notes.md) |
| **Server** | You | Support ended on February 15, 2024. Don't use it |

These pages are mostly about Data Center. Data Center runs on one node or as a cluster.

## The Parts

| Part | What it holds | If it fails |
|---|---|---|
| Load balancer | Sends each person to one node. It needs *sticky sessions* **and** WebSockets | Nobody can reach Jira |
| Node | Runs Jira. Its **local home** has settings, logs and the search index | People on that node lose their session, and move to another node |
| Database | Tickets, comments, users, workflows, settings | All of Jira stops |
| Shared home | Attachments, apps, avatars, keys, exports | Attachments don't open. New nodes can't start |

**The database and the shared home exist only once.** A cluster doesn't protect you if one of them is lost. You need [backups](../../operations/backup-restore/index.md).

## Local Home and Shared Home

- **Local home:** `/var/atlassian/application-data/jira` on each node. It must be on a **local disk**. Atlassian doesn't support NFS here, because the search index would break
- **Shared home:** one folder that all nodes reach by the same path. NFS 4.0 and 4.1 are supported

```properties
# <local home>/cluster.properties
jira.node.id = node1
jira.shared.home = /data/jira/sharedhome
```

Each node needs its own `jira.node.id`.

Atlassian's NFS options:

```text
rw,nfsvers=4.1,lookupcache=pos,noatime,intr,rsize=32768,wsize=32768,_netdev
```

## How Nodes Talk to Each Other

Each node keeps data in memory. If something changes, the node tells the others. Jira uses **Ehcache** for this, on ports **40001** and **40011**.

!!! danger "Close these two ports to everyone else"
    Atlassian warns that open Ehcache ports can let someone take over Jira. Allow only the other nodes. See [Ports](../ports.md).

The old page named port 5701. Jira doesn't use it.

## Node States

**Administration > System > Clustering** shows them:

| State | Meaning |
|---|---|
| ACTIVE | The node works |
| NO HEARTBEAT | No sign of life for about 5 minutes. It may also be starting |
| OFFLINE | After two days without a sign of life, or after you set it. Two days later Jira removes it from the list |

## The Search Index

Each node has its own copy, in `<local home>/caches/indexesV2`. Search, boards and filters use it. If the index is wrong, tickets are **missing in search but not lost**: they're in the database.

Jira can use OpenSearch in place of its own index. See [Atlassian's guide](https://confluence.atlassian.com/adminjiraserver/configuring-opensearch-for-jira-1620511851.html).

## See also

- [Ports](../ports.md)
- [Install and Upgrade](../../operations/install-upgrade/index.md)
- [Diagnostics](../../troubleshooting/diagnostics/index.md)
