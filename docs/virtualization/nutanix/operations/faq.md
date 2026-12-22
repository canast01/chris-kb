---
tags:
  - nutanix
  - faq
description: "Short answers to common Nutanix questions: which AOS version to use, RF2 or RF3, how full a cluster may get, upgrades without downtime, and slow VMs."
---
# Nutanix — FAQ

<div class="kb-summary">
Short answers, with links to the full page.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

## General

### Which AOS version should I use?

The newest release that your hardware, Prism Central and backup product support. Check the dates in [Release Notes](../../release-notes/): every 6.x release is out of support.

### What's the difference between Prism Element and Prism Central?

Prism Element runs on every cluster and manages that cluster. Prism Central is a separate VM that manages many clusters, and has features such as categories, recovery plans and the v4 API.

### Do VMs stop when Prism Central is down?

No. VMs keep running, and you can manage each cluster in Prism Element. You can't use Prism Central's own features until it's back.

---

## Design

### Redundancy factor 2 or 3?

Factor 2 keeps two copies and is right for most clusters. Factor 3 keeps three copies, takes two failures, and needs at least five nodes for that. Consider it for clusters with more than 16 nodes. See [Design Standards](../../architecture/design-standards/).

### How full may a cluster get?

Stay below the **resilient capacity** that Prism shows. Above it, the cluster can't rebuild everything after a node failure. At 95% of the storage pool, it becomes read-only.

### Can I give the Controller VM less memory?

No. It runs your storage. Keep at least the size that Foundation sets.

### Should I use jumbo frames?

Not on the CVMs. Their MTU stays at 1500, and Nutanix doesn't support a higher value.

---

## Daily work

### How do I find the AOS version?

In Prism, choose your user name, then **About Nutanix**. Or run `ncli cluster version` on a CVM.

### Can I upgrade without downtime?

Yes, when the cluster has at least three nodes, Data Resiliency is OK, and all VMs can move to another host. LCM upgrades one node after the other. VMs with passthrough devices or host affinity need downtime when hosts restart. See [Procedures](../procedures/).

### How do I add a node?

**Hardware → + Expand Cluster** in Prism Element. See [Procedures](../procedures/).

### Can I take a snapshot of a CVM before a change?

No, never. It can damage the cluster.

---

## Problems

### Prism says that a node is down. What now?

VMs on a failed host start again on other hosts, if there's enough memory. If only the CVM is down, VMs keep running through another CVM. Check whether the other nodes are healthy, and don't touch a second node. See [Common Issues](../../troubleshooting/common-issues/).

### A VM is slow. Where do I start?

In Prism, compare the VM's latency with that of the cluster. If only this VM is slow, look at its CPU, memory and disks. If all VMs are slow, check for a failed disk or node, a rebuild, a nearly full cluster, or network errors.

### When do I call Nutanix Support?

At once, when VMs are down, data isn't available, or a second part fails. See [Escalation](../../troubleshooting/escalation/).

---

## Backup

### Are Nutanix snapshots a backup?

Not alone, because they're on the same cluster. See [Backup & Restore](../backup-restore/).

### Can I restore one VM?

Yes. Open the VM in Prism Central, go to **Recovery Points**, and choose **Clone**. That leaves the original as it is.

### Do I need to back up Prism Central?

Yes. Turn it on under **Settings → Prism Central Backups**. The settings of each cluster are stored on all its nodes.

---

## See also

- [Nutanix — How It Works](../../architecture/how-it-works/)
- [Nutanix — CLI Reference](../cli-reference/)
