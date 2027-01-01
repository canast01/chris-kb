---
tags:
  - troubleshooting
  - vmware
  - vsan
description: "Real vSAN faults from Broadcom articles and release notes, with affected versions and fixes."
---
# vSAN — Known Issues

<div class="kb-summary">
Faults that Broadcom has confirmed, with the versions and the fix. Each one links to its source.

*Applies to: vSAN 9.x (VCF/VVF 9) and vSAN 8.0 U3 (support ends 2027-10-11)*
</div>

## Before you begin

- **Find your version:** `esxcli system version get`
- **Look at the health first:** `esxcli vsan health cluster list`
- **OSA or ESA?** Some faults only affect one of them. See [How It Works](../architecture/how-it-works.md)
- This list is short on purpose. For everything else, search the [Broadcom knowledge base](https://knowledge.broadcom.com/)

!!! danger "Is data at risk?"
    If objects are *inaccessible* or have *reduced availability*, don't restart hosts and don't remove disks. Open a case first. See [Escalation](escalation.md).

## File Service

| What happens | Affected | Fix |
|---|---|---|
| **After an upgrade, some files or folders can't be opened.** Only shares that existed before | 8.0 U3e, U3f and U3g, 8.0 U2e, 9.0.0 and 9.0.1 | 8.0 U3h or later. For 9.x, see [KB 417208](https://knowledge.broadcom.com/external/article/417208) |
| Shares are down, and the file servers move from host to host | 8.0 before U3h | 8.0 U3h. Support helps to repair it: [KB 411416](https://knowledge.broadcom.com/external/article/411416) |
| The disk of a file server fills up with logs | 8.0 | 8.0 U3h or 9.0.1: [KB 385741](https://knowledge.broadcom.com/external/article/385741) |
| The health page still warns about the first fault after the update | 8.0 U3h | False alarm. Run the online health check again: [KB 427038](https://knowledge.broadcom.com/external/article/427038) |

## Cluster and Network

| What happens | Cause | Fix |
|---|---|---|
| The witness or a host is alone, but `vmkping` works | A vSAN port is blocked, or only open one way | Open [all vSAN ports](../architecture/ports.md) in both directions: [KB 393755](https://knowledge.broadcom.com/external/article/393755), [KB 430705](https://knowledge.broadcom.com/external/article/430705) |
| The witness host crashes when you make a stretched cluster out of an existing one | The host was put into maintenance with *Ensure accessibility* | Use *Full data migration*: [release notes](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/release-notes/vmware-vsan-803-release-notes.html) |

## Resync and Space

| What happens | Affected | Fix |
|---|---|---|
| Parts of RAID-6 objects stay in resync, without progress | ESA, 8.x | Open a case: [KB 397379](https://knowledge.broadcom.com/external/article/397379) |
| Data doesn't move to other disks, although some are more than 80% full | OSA with deduplication | No fix. Add space earlier: [release notes](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/release-notes/vmware-vsan-803-release-notes.html) |
| You deleted files in a share, but the space isn't free | 8.0 U3 | It takes time, and small pieces may stay: [release notes](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/release-notes/vmware-vsan-803-release-notes.html) |

## Snapshots and Data Protection

| What happens | Affected | Fix |
|---|---|---|
| vSAN data protection doesn't start for a virtual machine | ESA, 8.0 U3 | It has a normal snapshot. Delete it: [release notes](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/release-notes/vmware-vsan-803-release-notes.html) |
| A planned snapshot is missing from the list | ESA, 8.0 U3 | Expected now and then. The next ones aren't affected |

## Not a Fault

| What you see | Why |
|---|---|
| Many warnings while you upgrade the cluster | Hosts have different versions for a while. Look again at the end: [KB 428873](https://knowledge.broadcom.com/external/article/428873) |
| Objects are *absent* during maintenance | vSAN waits 60 minutes before it copies the data somewhere else. See [Component States](../architecture/component-states.md) |
| An alert at about 70% used space | vSAN needs free space for repairs |

## See also

- [vSAN — Common Issues](common-issues.md)
- [vSAN — Diagnostics](diagnostics.md)
- [ESXi — Known Issues](../../esxi/troubleshooting/known-issues.md)
