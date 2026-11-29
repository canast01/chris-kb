---
tags:
  - netbackup
  - faq
  - operations
description: "Common questions about Cohesity NetBackup operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# Cohesity NetBackup — Frequently Asked Questions

*Applies to: NetBackup 11.x*

<div class="kb-summary">
Common questions about Cohesity NetBackup operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![Cohesity NetBackup — Frequently Asked Questions](../../../../assets/backup-netbackup-operations-faq.svg)

## General

**Q: What NetBackup version is recommended for new deployments?**
A: The current release is NetBackup 11.2.0.1 (GA 2026-09-08); see the [release notes](../release-notes.md) for GA and end-of-support dates. Check the installed version with `bpgetconfig -g <primary-server> -L`.

**Q: How do I check the current NetBackup version?**
A: `bpgetconfig -g <hostname> -L` (shows the version name and number for that host)

## Configuration

**Q: What is the default policy schedule type and when should it change?**
A: Full + Differential Incremental is the default. Switch to Cumulative Incremental when recovery time matters more than storage (fewer tapes/disks to restore). Use `Accelerator` for VMware/NDMP.

**Q: How do I enable NetBackup Instant Recovery for fast VM restores?**
A: Configure a AdvancedDisk or snapshot-capable storage unit. Enable `Instant Recovery` in the policy. The VM is made available directly from the backup image while data is migrated in the background.

## Operations

**Q: How do I upgrade NetBackup master and media servers without disrupting jobs?**
A: Upgrade the master server first. Then upgrade media servers one at a time — drain running jobs first. Clients can be upgraded last; check the compatibility list for supported back-level client versions.

**Q: What is the correct procedure to add a new media server?**
A: Install NetBackup on the new server, then run `bpsetconfig` on the master to add it as a media server. Verify with `bpclntcmd -self` from the new host. Add storage units pointing to the new server.

## Troubleshooting

**Q: Job fails with 'Status 96: unable to allocate new media for backup'. What does it mean?**
A: The scratch pool is empty. Add new tapes or disk to scratch pool, or check for expired media that hasn't been recycled. Run `vmquery -a -b` to list media and their status.

**Q: Backup window is being exceeded — where do I start?**
A: Check Media Server utilisation. Increase multiplexing (MPX) on storage units. Add media servers. Review policy schedules — consolidate small clients into fewer larger jobs. Use Accelerator for VMware.

## Backup and Recovery

**Q: How often should I back up the NetBackup catalog?**
A: Catalog backups run from a catalog backup policy (policy type NBU-Catalog); schedule it at least daily, write it to storage separate from the primary server, and verify the last successful catalog backup daily (`bpbackupdb -p <catalog-policy> -s <schedule>` starts one on demand).

**Q: Can I restore a single file without restoring the full backup image?**
A: Yes — use `bprestore` with the file names (or `-f <listfile>`) for specific files, or use the BAR (Backup, Archive, Restore) GUI. For VMware, use Instant Recovery and mount the backup as a datastore.

## See Also

- [NetBackup Operations](index.md)
- [NetBackup Troubleshooting](../../troubleshooting/)
