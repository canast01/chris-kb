---
tags:
  - confluence
  - architecture
description: "How Confluence Data Center works: nodes, load balancer, database, shared home, search index and Synchrony, and what happens when one fails."
---
# Confluence — How It Works

<div class="kb-summary">
The parts of Confluence Data Center, and what happens when one of them fails.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: down
u: "People"
lb: "Load balancer"
n1: "Node 1\nown search index\nand Synchrony"
n2: "Node 2\nown search index\nand Synchrony"
db: "Database\npages and settings"
sh: "Shared home\nattachments and keys"
u -> lb
lb -> n1
lb -> n2
n1 <-> n2: "Hazelcast"
n1 -> db
n2 -> db
n1 -> sh
n2 -> sh
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Three Kinds of Confluence

| Kind | Who runs it | State |
|---|---|---|
| **Cloud** | Atlassian | Atlassian updates it. You can't reach its database or files |
| **Data Center** | You | **Ends on March 28, 2029.** After that it's read-only. See [Release Notes](../../release-notes.md) |
| **Server** | You | Support ended on February 15, 2024. Don't use it |

These pages are mostly about Data Center. It runs on one server or as a cluster.

## The Parts

| Part | What it holds | If it fails |
|---|---|---|
| Load balancer | Keeps each person on one node (*session affinity*). WebSockets help the editor | Nobody can reach Confluence |
| Node | Runs Confluence. Its **local home** has the search index, logs and settings | People on that node move to another one |
| Database | Pages, comments, users, rights, settings | All of Confluence stops |
| Shared home | Attachments, keys, exports | Attachments don't open |
| Synchrony | Lets several people edit one page at the same time | People can't edit together |

**The database and the shared home exist only once.** A cluster doesn't protect you if one of them is lost. You need [backups](../../operations/backup-restore/index.md).

## Local Home and Shared Home

| Folder | Where | What is in it |
|---|---|---|
| Local home | Each node, on a **local disk**. The Linux installer uses `/var/atlassian/application-data/confluence` | `confluence.cfg.xml`, `index/`, `journal/`, `logs/` |
| Shared home | One folder that all nodes reach by the same path. NFS is fine here | `attachments/`, `secrets-config.yaml`, `keys/`, `secured/`, `restore/`, and its own `confluence.cfg.xml` |

- **The search index is in the local home,** on every node. The old page said it was in the shared home
- Atlassian doesn't support NFS for the local home, because the search index needs a local disk
- Without a cluster, attachments are in `<home>/attachments`, and the shared files are in `<home>/shared-home`
- In AWS, attachments can be in S3. See [Atlassian's guide](https://confluence.atlassian.com/doc/configuring-s3-object-storage-1206794554.html)

Source: [important directories](https://confluence.atlassian.com/doc/confluence-home-and-other-important-directories-590259707.html).

## Pages and Spaces

- A **space** holds pages in a tree. Each space has its own permissions
- A page can have **restrictions**. A *view* restriction also covers the pages below it. An *edit* restriction doesn't
- Confluence keeps every version of a page, until a [retention rule](../../operations/procedures/index.md#old-versions-and-trash) removes them

## How Nodes Work Together

Each node keeps data in memory. Confluence uses **Hazelcast** to keep it the same on all nodes, on port **5801**. The nodes find each other by multicast, by a list of addresses, or through AWS.

If two nodes use one database but can't see each other, Confluence **stops itself**. Atlassian calls this a *cluster panic*. It protects your data. See [Common Issues](../../troubleshooting/common-issues/index.md#cluster-panic).

## Editing Together

**Synchrony** sends each change to the other people on the page.

| Who runs Synchrony | When |
|---|---|
| Confluence itself | The normal way. Atlassian recommends it. Nothing to install |
| You, as a separate cluster | Only if you need full control. You must also update it yourself |

At most **12 people** can edit one page at the same time.

## Search

Each node has its own index. A changed page goes into the database first, and into the index a little later. If the index is wrong, pages are **missing in search but not lost**.

Confluence can use OpenSearch in place of its own index.

Source: [clustering](https://confluence.atlassian.com/doc/clustering-with-confluence-data-center-790795847.html), [Synchrony setups](https://confluence.atlassian.com/doc/possible-confluence-and-synchrony-configurations-958779064.html).

## See also

- [Ports](../ports.md)
- [Install and Upgrade](../../operations/install-upgrade/index.md)
- [Diagnostics](../../troubleshooting/diagnostics/index.md)
