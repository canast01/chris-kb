---
tags:
  - vmware
  - vsphere-replication
description: "The key changes in vSphere Replication 9.x and the move to Protection and Recovery 9.1."
---
# VMware vSphere Replication — Release Notes

<div class="kb-summary">
The key changes in vSphere Replication 9.x and the move to Protection and Recovery 9.1.

*Applies to: vSphere Replication 9.0.x*
</div>
![Release Notes](../../../../assets/vsphere-replication-release-notes.svg)

## Version History

| Version | What to know | Source |
|---|---|---|
| 9.0.x | These pages were checked against the 9.0 guide. Earlier or later releases can differ | [9.0 guide](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/vsphere-replication-administration/about-vmware-vsphere-replication.html) |
| 9.0.3 and later | **Only Enhanced replication** is supported | [9.1.2.0 release notes](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/release-notes/protection-and-recovery-9120-release-notes.html) |
| 9.1 | Uses a combined appliance. The **separate vSphere Replication and Site Recovery appliances are deprecated** | [Transition article](https://knowledge.broadcom.com/external/article/444864/vcf-protection-and-recovery-91-transitio.html) |
| 9.1.x | **The last release with saved recovery points** (MPIT) for vSphere Replication | [9.1.2.0 release notes](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/release-notes/protection-and-recovery-9120-release-notes.html) |

The old table had wrong or unconfirmed dates and features for 8.x, so it was removed. Check
the release notes for **your exact build** and both connected sites.

## Upgrade Path

There's no in-place ISO upgrade from the separate 9.0.2 appliance to 9.1. Broadcom says the
normal path **converges through 9.0.4**. Use the
[upgrade checks](operations/install-upgrade.md#move-from-902-to-91), and plan to protect
every VM during the move. Its smaller-site method **deletes active replications**, and isn't
for setups with protection groups or recovery plans.

## Key Terms

**Enhanced replication**
: Sends changes directly between source and target ESXi hosts. It has different network and
  version requirements from legacy replication.

**MPIT**
: Multiple Point in Time recovery. It keeps several recovery points for a replica.

---

## See also

- [vSphere Replication — Install & Upgrade](operations/install-upgrade.md)
- [vSphere Replication — Known Issues](troubleshooting/known-issues.md)
