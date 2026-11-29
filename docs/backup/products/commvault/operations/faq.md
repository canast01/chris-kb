---
tags:
  - commvault
  - faq
  - operations
description: "Common questions about Commvault operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# Commvault — Frequently Asked Questions

*Applies to: Commvault 11.44 LTS / 11.46 Innovation*

<div class="kb-summary">
Common questions about Commvault operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![Commvault — Frequently Asked Questions](../../../../assets/backup-commvault-operations-faq.svg)

## General

**Q: What Commvault version is recommended for new deployments?**
A: The current long-term support release, 11.44 (latest maintenance release 11.44.30, November 2026). Use an Innovation release (11.46) only if you need a capability not yet in LTS ([Commvault releases](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html)). Check the CommServe version under CommCell Console → Help → About.

**Q: How do I check the current Commvault version?**
A: In the CommCell Console, use Help → About. `qlogin` only logs on to the CommServe; it does not report the version ([qlogin](https://documentation.commvault.com/11.46/commcell-console/qlogin.html)).

## Configuration

**Q: What is the default deduplication setting and when should it change?**
A: DDB deduplication is enabled by default for disk libraries. Disable it only for already-compressed data (e.g., encrypted backups, video) where dedup ratio is below 1.1x.

**Q: How do I enable Commvault Air Gap Protect for immutable backups?**
A: Configure cloud storage with object lock (for example an Amazon S3 bucket with object lock enabled), then enable **Storage lock** in the Immutability section of the cloud storage in Command Center ([Configuring Storage Lock](https://documentation.commvault.com/11.46/software/configuring_storage_lock.html)). Enabling storage lock is irreversible and you cannot lower the retention afterwards. Contact Commvault for Air Gap Protect licensing.

## Operations

**Q: How do I upgrade Commvault across MediaAgents without disrupting jobs?**
A: Upgrade the CommServe first, then MediaAgents one at a time. Drain running jobs before upgrading each MA. Use the Commvault Update Manager (push upgrades) via CommCell Console → Software → Install/Update Software.

**Q: What is the correct procedure to add a new MediaAgent?**
A: Install the Commvault package on the new server, register it to the CommServe, then configure disk/tape libraries. Verify connectivity with a readiness check, `qoperation checkready -c <new_ma_client_name>`, from the CommServe ([qoperation checkready](https://documentation.commvault.com/11.46/commcell-console/qoperation_checkready.html)).

## Troubleshooting

**Q: Job shows 'Media Mount Timeout'. What does it mean?**
A: The MediaAgent cannot mount the required media within the timeout period. Check tape library door, drive availability, and scratch pool. For disk, verify the library path is accessible.

**Q: Backup throughput degraded after adding new clients — where do I start?**
A: Check MA resource utilisation (CPU, disk I/O). Review streams per Storage Policy. Verify network bandwidth between clients and MA. Check DDB store fragmentation — run DDB verification.

## Backup and Recovery

**Q: How often should I back up the CommServe database?**
A: Daily automated DR backups are configured by default. Verify under CommCell Console → CommServe → Disaster Recovery Backup. Store copies off-site. Test restore quarterly.

**Q: Can I restore a single file without a full job restore?**
A: Yes — use the Browse and Restore wizard in CommCell Console or the Web Console. Select the client, subclient, and point-in-time, then browse to the specific file or folder.

## See Also

- [Commvault Operations](index.md)
- [Commvault Troubleshooting](../../troubleshooting/)
