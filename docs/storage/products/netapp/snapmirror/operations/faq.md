---
tags:
  - netapp-snapmirror
  - faq
  - operations
description: "Answers to common questions about SnapMirror health, schedules, maintenance and failover."
---
# NetApp SnapMirror — Frequently Asked Questions

<div class="kb-summary">
Answers to common questions about SnapMirror health, schedules, maintenance and failover.

*Applies to: NetApp ONTAP 9.x · SnapMirror*
</div>
![NetApp SnapMirror — Frequently Asked Questions](../../../../../assets/storage-netapp-snapmirror-operations-faq.svg)

## General

**Q: How do I check every relationship?**
A: Use the [health checks](health-checks.md) on every **destination** cluster, and compare
the full list with your records. `healthy: true` doesn't mean that lag is within your RPO.

**Q: How do I check the version?**
A: SnapMirror is part of ONTAP, so run `cluster image show` on each cluster.

## Configuration

**Q: Does a relationship have a schedule by default?**
A: It depends on the policy. Some include a schedule, such as the hourly one in
`Asynchronous`. Check both the relationship and its policy. If neither has a schedule, you
have to update it yourself. When you create a schedule, `-hour 0 -minute 0` runs once
a day. For an hourly schedule, use `-hour all -minute 0`.

**Q: How do I limit the transfer rate?**
A: `snapmirror modify -destination-path <path> -throttle <KB/s>`. A low limit can increase
lag, so check your RPO.

**Q: How do I turn on network compression?**
A: Set it in the SnapMirror **policy**, not the relationship. Check the command reference
for your ONTAP version. Changing the policy affects every relationship that uses it.

## Operations

**Q: How do I pause SnapMirror for maintenance?**
A: See [Quiesce and Resume](procedures.md#quiesce-and-resume). **Don't use quiesce with
active sync**, and follow NetApp's upgrade steps for your version.

**Q: How do I create a relationship?**
A: Use [Deploy](../deploy/index.md).

## Troubleshooting

**Q: Why is lag above my RPO?**
A: Check the last transfer error, schedule, throttle, network and free space. For a vault,
also check that its policy has new matching snapshots to copy.

## Backup and Recovery

**Q: The source is gone. Should I run a resync?**
A: **No.** Make sure nothing can write to the old source, then follow the
[unplanned failover](procedures.md#failover-procedure) steps. Resync later, only after
you've confirmed which copy has the data you need.

**Q: How do I restore an older copy?**
A: Use [Backup & Restore](backup-restore.md). Don't break or reverse a vault.

---

## See Also

- [NetApp SnapMirror Operations](index.md)
- [NetApp SnapMirror Troubleshooting](../../../../troubleshooting/index.md)
