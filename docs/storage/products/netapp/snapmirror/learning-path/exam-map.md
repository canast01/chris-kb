---
tags:
  - netapp
  - learning-path
  - certification
description: "NetApp exam topics on data protection (NS0-165 and NS0-528) and the SnapMirror or SnapCenter page to read for each one, with practice questions."
---
# SnapMirror — Exam Map

<div class="kb-summary">
The NetApp exam topics on data protection, and the page to read for each one.

*Applies to: NS0-165 · NS0-528*
</div>

```d2
direction: right
a: "NCDA\nNS0-165\none part of it"
b: "NCIE Data Protection\nNS0-528\nall of it"
a -> b: "first pass this one"
```

!!! note "What was checked"
    The exam topics come from the public pages of two training partners, read in December 2026. Exams change, so check NetApp's own page too.

## The Two Exams

| | NCDA, ONTAP | NCIE Data Protection |
|---|---|---|
| **Exam** | NS0-165 | NS0-528 |
| **Level** | Administrator | Specialist |
| **Data protection** | One of eight parts | The full exam |
| **You need first** | Nothing | NCDA |
| **Experience** | 6 to 12 months with ONTAP | 6 to 12 months with replication and recovery |

!!! warning "Check the exam number before you book"
    One training partner lists **NS0-528**, updated in April 2026. Another still lists the older **NS0-527**. NetApp's own page couldn't be read by our tools. **Look there before you pay:** `netapp.com`, *Learning Services*, *Certifications*.

Source: [NS0-165](https://www.globalknowledge.com/en-be/products/netapp/ns0-165) and [NS0-528](https://www.globalknowledge.com/en-be/products/netapp/ns0-528) at Global Knowledge, [NS0-527](https://www.flane.co.uk/certification/ncie-dp) at Fast Lane, read on December 31, 2026

## NS0-165: Data Protection

| Topic | Read |
|---|---|
| ONTAP data protection solutions | [How It Works](../architecture/how-it-works.md), [Policies and Layouts](../architecture/policies-and-topologies.md) |
| Business continuity concepts | [Active Sync](../operations/active-sync.md), [Storage VM Recovery](../operations/svm-dr.md) |
| Troubleshoot data protection | [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md) |

The other seven parts: [ONTAP Learning Path](../../ontap/learning-path/index.md).

## NS0-528: All Parts

| Part | Read |
|---|---|
| **1. Data protection solutions:** choose, write down, know what depends on what | [Design Standards](../architecture/design-standards.md), [Policies and Layouts](../architecture/policies-and-topologies.md), [Ports](../architecture/ports.md) |
| **2. ONTAP core features:** redundancy, efficiency, hybrid cloud | [How It Works](../architecture/how-it-works.md), [Cloud and S3](../operations/object-storage.md) |
| **3. Data protection software:** install and run it | [SnapCenter](../../snapcenter/index.md) |
| **3. Kubernetes applications** | No page yet |
| **4. Active sync** | [Active Sync](../operations/active-sync.md) |
| **4. SVM disaster recovery** | [Storage VM Recovery](../operations/svm-dr.md) |
| **5. Troubleshooting** | [Diagnostics](../troubleshooting/diagnostics.md), [Common Issues](../troubleshooting/common-issues.md) |
| **5. Recovery steps** | [Procedures](../operations/procedures.md#failover-procedure) |
| **5. Restore steps** | [Backup & Restore](../operations/backup-restore.md) |

## Questions to Test Yourself

These are our own questions, not real exam questions.

??? question "A vault is healthy, but the weekly snapshots are missing on the copy. Why?"
    The label on the source and the label in the policy rule aren't the same. Or the snapshot has no label.

??? question "What is the difference between Sync and StrictSync?"
    If the copy fails, **Sync** lets the clients keep working. **StrictSync** stops them, so both sides stay the same.

??? question "The Mediator is down. Is the data still copied?"
    Yes. But no failover is possible, planned or automatic.

??? question "You fail over an SVM with LUNs. The servers see nothing. Why?"
    The igroups, the SAN interfaces and the serial numbers of the LUNs aren't copied. You must map the LUNs again.

??? question "Can you put long-term snapshots on the middle copy of a cascade?"
    No. Only on the last one.

??? question "You want to copy an ONTAP S3 bucket to Amazon S3, and take over there. Is that possible?"
    No. Amazon S3 works for backup and restore only. For a takeover, the target must be ONTAP S3 or Cloud Volumes ONTAP.

## What This Map Doesn't Cover

- **MetroCluster:** the older exam lists it. There is no page about it here
- **Kubernetes** protection from NetApp
- **NetApp Backup and Recovery:** only a short overview in [Cloud and S3](../operations/object-storage.md)

## See also

- [Learning Path](index.md)
- [SnapCenter Learning Path](../../snapcenter/learning-path/index.md)
