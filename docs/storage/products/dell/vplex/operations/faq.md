---
tags:
  - dell-vplex
  - faq
  - operations
description: "Dell VPLEX FAQ: versions, cache mode, Metro latency limit, non-disruptive upgrades, adding back-end storage, metadata backups and Metro link outages, from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Frequently Asked Questions

*Applies to: Dell EMC Storage*

<div class="kb-summary">
Common questions about Dell VPLEX operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>

![Dell VPLEX — Frequently Asked Questions](../../../../../assets/storage-dell-vplex-operations-faq.svg)

## Before you begin

Answers come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026) unless they
say otherwise. Check Dell's documents for your own version.

## General

**Q: How do I check the GeoSynchrony version?**
A: At the `VPlexcli:/>` prompt, run `version -a`. `health-check` also shows the product version.

**Q: Which version should I run?**
A: One that Dell still supports, with current patches. Check Dell's release notes and support site. This page
doesn't recommend a version, because that changes.

## Configuration

**Q: What cache mode do VPLEX virtual volumes use?**
A: Dell's guide lists the cache mode as **synchronous (write-through)**.

**Q: What WAN latency does a VPLEX Metro allow?**
A: The configuration limits in the guide's `health-check --limits` example show a maximum WAN round-trip time of
**5 ms** for a Metro. Check `health-check --limits` on your own system.

## Operations

**Q: How do I upgrade GeoSynchrony without disrupting hosts?**
A: With a non-disruptive upgrade (NDU), following the upgrade procedure in Dell's SolVe Desktop. `ndu pre-check`
must run **within 24 hours** before `ndu start`, and every issue it finds must be fixed first. `ndu status` shows
progress. See [Install and Upgrade](install-upgrade.md).

**Q: How do I add new back-end storage?**
A: Zone the array to the VPLEX back-end ports and present the LUNs, then run `array re-discover`, claim the storage
volumes (`array claim` or `storage-volume claim`), and build extents, devices and virtual volumes. See
[Procedures](procedures.md#create-a-virtual-volume).

## Troubleshooting

**Q: What do I check first when something looks wrong?**
A: `health-check` and `cluster status`. The health indications explain any state that isn't **ok**. See
[Diagnostics](../troubleshooting/diagnostics.md).

**Q: I/O stopped at both clusters of a Metro. What now?**
A: The clusters have probably lost contact, and the detach rule needs someone to choose a winner. Don't guess: the
winner keeps its writes and the other cluster's changes are discarded. Follow
[Procedures](procedures.md#metro-inter-cluster-link-outage) with the application owners, or open a Dell case.

## Backup and Recovery

**Q: How do I back up the VPLEX configuration?**
A: The configuration (metadata) lives on the **meta-volume**. `configuration metadata-backup` selects the backup
volumes and creates the first backup; the guide says each backup volume must be at least as large as the active
meta-volume (currently 78 GB per storage volume). See [Backup and Restore](backup-restore.md).

---

## See Also

- [Dell VPLEX Operations](index.md)
- [Dell VPLEX Troubleshooting](../../../../troubleshooting/index.md)
