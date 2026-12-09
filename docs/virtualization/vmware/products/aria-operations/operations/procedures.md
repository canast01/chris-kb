---
description: "Aria Operations procedures: cluster offline and online, adding nodes and cloud proxies, adding accounts and exporting content, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware

---
# Aria Operations — Procedures

<div class="kb-summary">
Procedures for VMware Aria Operations 8.18 from Broadcom's guide: taking the cluster offline and online, adding nodes, adding cloud proxies and vCenter accounts, and exporting and importing content.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Cluster tasks are in the admin interface at `https://<primary-node>/admin`.

```mermaid
flowchart LR
    A["Admin UI"] --> B["Take Offline or<br/>Bring Online"]
    A --> C["Add nodes"]
    U["Main UI"] --> D["Cloud proxies,<br/>accounts, content"]
```

**Take the cluster offline or online**

In the admin interface, use **Take Offline** or **Bring Online** under the cluster status. Take it offline before
snapshots and backups.

**Add a node**

Deploy the OVA, open the new node and choose **Expand an Existing Installation**. Data nodes must be the same size as
the others.

**Add a cloud proxy**

Deploy the cloud proxy OVA and register it under **Administration > Cloud Proxies**.

**Add a vCenter account**

**Administration > Integrations > Accounts**, add a vCenter account with its credentials and collector group.

**Export and import content**

Export dashboards, views, super metrics and other content before upgrades, or use `ops-cli` (see
[CLI Reference](cli-reference.md)).

## Verify

- The cluster is online and new nodes, proxies and accounts are collecting

---

## See also

- [Aria Operations Health Checks](../health-checks/)
- [Aria Operations Common Issues](../../troubleshooting/common-issues/)
- [Aria Operations — CLI Reference](../cli-reference/)
