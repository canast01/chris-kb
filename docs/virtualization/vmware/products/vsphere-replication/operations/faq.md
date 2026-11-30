---
tags:
  - vsphere-replication
  - faq
  - operations
description: "Answers about vSphere Replication versions, RPOs, recovery tests, backups and upgrades."
---
# VMware vSphere Replication — Frequently Asked Questions

<div class="kb-summary">
Answers about vSphere Replication versions, RPOs, recovery tests, backups and upgrades.

*Applies to: vSphere Replication 9.0.x*
</div>
![VMware vSphere Replication — Frequently Asked Questions](../../../../../assets/virtualization-vmware-vsphere-replication-operations-faq.svg)

!!! danger "Recover isn't a test"
    vSphere Replication's **Recover** wizard offers two kinds of **real recovery**, and
    neither is a test. Don't use it for a drill. Use the
    [safe recovery test](procedures.md#safe-recovery-test) instead.

## General

**Q: Which version should I use?**
A: Use a supported combination for **both sites**. These pages cover the 9.0 guide, but the
separate appliance is deprecated in 9.1. See [release notes](../release-notes.md).

**Q: How do I check the version?**
A: Check the version in the appliance management page at `https://<appliance>:5480`. Check
both sites and any extra replication servers too.

## Configuration

**Q: What's the shortest RPO?**
A: It depends on your version, storage, setup and subscription. With Enhanced replication,
an RPO **under 5 minutes needs an extra subscription**. With OS quiescing, it must be at
least 15 minutes. Choose one your network can meet.

**Q: How many recovery points can I keep?**
A: Up to 24, if your RPO creates them often enough. vSphere Replication won't warn you if it
doesn't. **9.1.x is the final release with this feature** for vSphere Replication.

## Operations

**Q: Can I use Recover for a test?**
A: **No.** In Broadcom's 9.0 and 9.1 guides, both choices are real recoveries. Use
**Test**, followed by **Cleanup**, on a Site Recovery plan. See the [safe test](procedures.md#safe-recovery-test).

**Q: Can I upgrade without interrupting replication?**
A: Don't assume that you can. Check your exact upgrade path, plan for a gap in protection
and check every replication afterwards.

**Q: How do I protect a new VM?**
A: Follow the [replication steps](procedures.md#configure-replication-for-a-vm). It's not
protected until its first copy finishes and you've checked it.

## Troubleshooting

**Q: What does an RPO violation mean?**
A: The latest copy is older than your target allows. Check the network, storage, change rate,
quiescing and the RPO itself. The last successful replica **may still be usable**.

**Q: Replication uses too much bandwidth. What can I do?**
A: Check which VMs are sending the most data, including their first copies. Plan capacity,
add VMs in small groups and check the RPO. Test any traffic limit so it doesn't cause RPO
violations.

## Backup and Recovery

**Q: Does replication replace backups?**
A: **No.** Mistakes and ransomware changes can be replicated too.

**Q: What if the source site is down?**
A: This is a real incident. Check which copy is safe to use, and make sure the source can't
come back online with both VMs running. The **Use latest available data** choice can lose
recent changes. Follow the [recovery steps](procedures.md#recover-a-vm) with approval.

---

## See also

- [vSphere Replication Operations](index.md)
- [vSphere Replication Troubleshooting](../troubleshooting/index.md)
