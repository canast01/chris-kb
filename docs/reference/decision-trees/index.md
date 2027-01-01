---
tags:
  - decision-tree
  - design
description: "Questions that lead to a design: vSAN policies, NSX topology, disaster recovery, Aria products, storage, backup and automation tools."
---
# Decision Trees

<div class="kb-summary">
Questions that lead to a design.

*Applies to: VMware, storage, backup and automation*
</div>

<div class="kb-grid kb-grid-2">

<a class="kb-card" href="vsan-policy/">
  <strong>vSAN Storage Policy</strong>
  <span>How many failures, which RAID type, how many hosts.</span>
</a>

<a class="kb-card" href="nsx-topology/">
  <strong>NSX Topology</strong>
  <span>Gateways, Edge nodes and routing.</span>
</a>

<a class="kb-card" href="dr-tool/">
  <strong>Disaster Recovery Tool</strong>
  <span>How much data and time can you lose?</span>
</a>

<a class="kb-card" href="aria-selection/">
  <strong>Aria Products</strong>
  <span>Which one does what, and its name in VCF 9.</span>
</a>

</div>

## Which Storage?

| You need | Look at first |
|---|---|
| Storage inside the vSphere hosts, without an array | [vSAN](../../virtualization/vmware/products/vsan/index.md) |
| File shares and block storage from one system | [NetApp ONTAP](../../storage/products/netapp/index.md) or [Dell PowerStore](../../storage/products/dell/index.md) |
| Mostly block storage, easy to run | [Pure FlashArray](../../storage/products/pure/index.md) |
| Very many files, or object storage | Dell PowerScale, Pure FlashBlade or [Ceph](../../storage/products/ceph/index.md) |

This is only a start. **Before you buy,** test your own apps on it. Ask for the price of 5 years with support, and ask who in your team can run it. Every maker's numbers for speed and saved space are best cases.

## Storage That Loses Nothing

These names sound alike, but they don't do the same:

| Product | How it copies | Data you can lose |
|---|---|---|
| Pure **ActiveCluster** | Synchronous, up to 11 ms between the arrays | None |
| Pure **ActiveDR** | **Asynchronous,** all the time | A little. *Near* zero isn't zero |
| NetApp **MetroCluster** | Synchronous, the whole system | None |
| NetApp **SnapMirror active sync** (formerly SM-BC) | Synchronous, for chosen apps, less than 10 ms | None |
| NetApp **SnapMirror** (asynchronous) | On a schedule | Since the last update |

Sources: [ActiveCluster](https://support.everpuredata.com/r/activecluster/activecluster-introduction-overview), [ActiveDR](https://support.everpuredata.com/r/activedr/activedr-landing-page), [SnapMirror active sync](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/prerequisites-reference.html).

**Synchronous costs time.** Each write waits for the other site. And it copies mistakes at once, so you still need a backup.

## Which Backup Product?

[Veeam](../../backup/products/veeam/index.md), [Commvault](../../backup/products/commvault/index.md) and [NetBackup](../../backup/products/netbackup/index.md) can all protect VMs, servers and databases. Ask each of them:

1. Does it support **every** system that you have? Ask for the list
2. Can a copy be stored so that **nobody can delete it,** also not an admin?
3. How long does it take to restore **your** biggest server? Try it
4. What do you pay for: machines, terabytes or both?

## Which Automation Tool?

| You want to | Tool |
|---|---|
| Look something up, or make a report from vSphere | [PowerCLI](../../virtualization/vmware/products/powercli/index.md) |
| Build VMs and networks from files, always the same way | [Terraform](../../automation/terraform/index.md) |
| Set up and update what's **inside** the servers | [Ansible](../../automation/ansible/index.md) |
| Let users order VMs themselves | [Aria Automation](../../virtualization/vmware/products/aria-automation/index.md) |
| Connect systems with their own programs | [Python](../../automation/python/index.md) |

**Don't let two tools manage the same thing.** Each one undoes the changes of the other.
