---
tags:
  - netbackup
  - learning
  - certification
description: "Prepare for the Cohesity NetBackup exam COH-284: format, pass mark, the four sections, and a page in this knowledge base for each topic."
---
# NetBackup — COH-284 Exam Map

<div class="kb-summary">
Each topic of the NetBackup exam COH-284, and the page to read for it.

*Applies to: Exam COH-284 · NetBackup 11.3 for the pages*
</div>

```d2
direction: right
a: "Configure\n31 %"
b: "Monitor and\nmaintain 36 %"
c: "Tune\n10 %"
d: "Troubleshoot\n23 %"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, read in December 2026. **Nothing was run on a real NetBackup server.** Each section links to its source. Try everything on a test system first.

## The Exam

The full name is **Cohesity Certified Protection Professional - NetBackup**.

| | |
|---|---|
| Number | COH-284 |
| Time | 105 minutes |
| Pass mark | 65 % |
| Price | $200 |
| Where | At a test center, or online with a supervisor |
| Experience | About 9 months with NetBackup. No other exam is needed first |
| Valid for | 2 years |
| If you fail | You can try again after 14 days |

**Courses that Cohesity recommends:** NetBackup 11.0: Administration, and NetBackup 10.0: Advanced Administration. Each takes 5 days.

**COH-285** has the same topics, plus NetBackup appliances.

!!! note "Check these numbers before you book"
    The numbers above were on Cohesity's exam page on December 30, 2026. The percentages come from the preparation guide of September 2025. This knowledge base describes NetBackup 11.3, which is newer than the courses.

Source: [Exam page](https://www.cohesity.com/academy/certification/exam-vcs-284/)

## Configure (31 %)

| Topic | Read |
|---|---|
| Host properties | [Procedures](../operations/procedures/index.md), [Tuning](../operations/tuning/index.md) |
| Certificates between hosts | [Authentication](../security/authentication/index.md#certificates-between-hosts) |
| Disk and cloud storage, storage unit groups | [Deploy](../deploy/index.md#3-media-server-and-storage), [Storage unit groups](../operations/policies-lifecycles/index.md#storage-unit-groups) |
| Policies and protection plans | [Policies](../operations/policies-lifecycles/index.md) |
| Synthetic backups, true image restore, streams, checkpoints, Accelerator | [Policies](../operations/policies-lifecycles/index.md) |
| Lifecycle policies and replication | [Lifecycle policies](../operations/policies-lifecycles/index.md#lifecycle-policies) |
| Isolated recovery environment, WORM | [Detection and Isolation](../security/detection-isolation/index.md) |
| Client-side deduplication | [Tuning](../operations/tuning/index.md#send-less-data) |
| Keys | [Encryption](../security/encryption/index.md) |
| Catalog backup | [Deploy](../deploy/index.md#6-protect-the-catalog) |

## Monitor and Maintain (36 %)

**This is the biggest part.**

| Topic | Read |
|---|---|
| Verify, copy, import and expire backups | [Jobs and Images](../operations/jobs-images/index.md) |
| Cancel, suspend, resume, restart, priority | [Jobs and Images](../operations/jobs-images/index.md#what-you-can-do-with-a-job) |
| Restores | [Backup and Restore](../operations/backup-restore/index.md) |
| Roles | [Access Control](../security/access-control/index.md) |
| Updates with VxUpdate | [Jobs and Images](../operations/jobs-images/index.md#update-clients-from-the-primary-server) |
| Anomaly and malware detection | [Detection and Isolation](../security/detection-isolation/index.md) |
| Daily checks and reports | [Health Checks](../operations/health-checks/index.md) |

## Tune (10 %)

| Topic | Read |
|---|---|
| Find what is slow | [A Job Is Slow](../troubleshooting/diagnostics/index.md#a-job-is-slow) |
| Limits, streams and buffers | [Tuning](../operations/tuning/index.md) |

## Troubleshoot (23 %)

| Topic | Read |
|---|---|
| Status codes | [Common Issues](../troubleshooting/common-issues/index.md) |
| Job details and logs | [Diagnostics](../troubleshooting/diagnostics/index.md) |
| Connections between the servers and clients | [Diagnostics](../troubleshooting/diagnostics/index.md#2-the-connection), [Ports](../architecture/ports.md) |
| Catalog recovery | [Recover the Catalog](../operations/backup-restore/index.md#recover-the-catalog) |

## Questions Like in the Exam

These are our own questions, not real exam questions.

??? question "A client has 4 streams, but only one job runs at a time. Why?"
    **Maximum jobs per client** is 1 by default.

??? question "A backup job is green, but there is no second copy. Where do you look?"
    At the lifecycle policy: `nbstlutil list -image_incomplete -U`. The second copy is a job of its own, and it can start later.

??? question "A job fails with status 2111. What does it mean?"
    The policy asks for *any* storage unit, but all of them are set to **On Demand Only**. Choose one in the policy, or change the setting on one storage unit. See [status 2111](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v85321540-173888468).

??? question "Which retention type is dangerous with Accelerator?"
    **Expire after copy**. The next backup needs the last one, and it may be gone.

??? question "Can an administrator remove a lock in compliance mode?"
    No. Nobody can.

## What This Map Doesn't Cover

- **Appliances** (for COH-285): Cohesity's appliance guides weren't available to read, so there is no page about them
- **Snapshot Manager and universal shares** in depth
- **Tape** in depth

## See also

- [Learning Path](index.md)
- [CLI Reference](../operations/cli-reference/index.md)
