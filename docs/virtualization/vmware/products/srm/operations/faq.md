---
tags:
  - srm
  - faq
  - operations
description: "Answers to common Site Recovery Manager (SRM) questions about tests, upgrades, backups and recovery."
---
# VMware Site Recovery Manager — Frequently Asked Questions

<div class="kb-summary">
Answers to common Site Recovery Manager (SRM) questions about tests, upgrades, backups and recovery.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Find your question" {shape: rectangle}
s2: "Check your exact version" {shape: rectangle}
s3: "Follow the linked steps" {shape: rectangle}
s4: "Get approval before a change" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```

Product details come from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf) unless another guide is linked. For
step-by-step tasks, see [Procedures](procedures.md).

## General

**Q: Which SRM version should I use?**

A: Choose a supported version that works with your vCenter, ESXi and replication versions.
Check the [Interoperability Matrix](https://interopmatrix.vmware.com/Interoperability).
Don't rely on a version listed on an old page.

**Q: Is SRM the same as Live Site Recovery?**

A: Live Site Recovery is the newer name for SRM. The 9.0 guide uses both names. In 9.1, the
information is in the Protection and Recovery guide.

## Configuration

**Q: What's the difference between the replication types?**

A: vSphere Replication copies individual VMs and doesn't need a storage adapter (SRA).
Array-based replication is done by the storage array and needs an SRA. The least data you
could lose depends on the product, version and setup, so **don't promise zero data loss**.

**Q: Can I use array-based replication with vSAN?**

A: No. The 9.0 guide says vSAN can be used with vSphere Replication, but not array-based
replication.

**Q: What do encrypted VMs need?**

A: Their keys must be available at the recovery site, or they won't power on. Check the
[encryption requirements](../security/encryption.md#encrypted-vms) before you need them.

## Operations

**Q: What order should I upgrade in?**

A: It depends on your versions. Generally, upgrade vSphere Replication, SRM and the SRA
before vCenter at each site. vCenter must **already be on a supported version** before you
upgrade SRM. If you upgrade one site at a time, start with the protected site. If each site
protects the other, start with the most critical one. Always [back up the
database](backup-restore.md#back-up-the-database) and follow the [upgrade
steps](install-upgrade.md).

**Q: Can a test change production?**

A: **Yes. Tests can run custom steps**, even when the test VMs are isolated. A step can
also be missing from the list and still run. Always follow the [safe test
steps](procedures.md#safe-recovery-test).

**Q: How often should I test a recovery plan?**

A: Agree this with the app owners, and follow your company's rules. Think about another
test after important changes. Get approval each time, and don't run a real migration just
to practice unless the business has approved it.

## Troubleshooting

**Q: A recovery failed. Should I run it again?**

A: **Not yet.** Check which VM copies are running at both sites, then contact your incident
lead and Broadcom Support. Use the [escalation steps](../troubleshooting/escalation.md).

**Q: Should I delete a placeholder or leftover disk to clear an error?**

A: **No.** A leftover disk could be the only good copy of a VM. The guide only says to
remove a leftover placeholder after its protection group **and** recovery plan have both
been deleted. See [known issues](../troubleshooting/known-issues.md).

## Backup and Recovery

**Q: Is a snapshot or vCenter backup enough to protect SRM?**

A: **No.** Back up the SRM database at each site. Broadcom says that without a database
backup, a failed upgrade loses all SRM data. A configuration export doesn't replace it.

**Q: Can I go back after a disaster recovery?**

A: Often, if the original site is working and the recovery finishes without errors. You
need a planned migration **before** reprotect. Then use another planned migration to move
back, and reprotect again. Follow [how failback
works](../architecture/how-it-works.md#reprotect-and-failback).

---

## See Also

- [VMware Site Recovery Manager Operations](index.md)
- [VMware Site Recovery Manager Troubleshooting](../troubleshooting/index.md)
