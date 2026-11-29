---
tags:
  - veeam
  - faq
  - operations
description: "Common questions about Veeam Backup & Replication operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# Veeam Backup & Replication — Frequently Asked Questions

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*

<div class="kb-summary">
Common questions about Veeam Backup & Replication operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![Veeam Backup & Replication — Frequently Asked Questions](../../../../assets/backup-veeam-operations-faq.svg)

## General

**Q: What Veeam version is recommended for new deployments?**
A: Veeam Backup & Replication v13 (13.1.2, build 13.1.2.57, released 2026-10-27 per [Veeam KB2680](https://www.veeam.com/kb2680)) is current; 12.3.2 remains the latest v12 line. Check under Main Menu → Help → About. Keep the VBR server updated — older agents and proxies continue to work with newer VBR servers.

**Q: How do I check the current Veeam Backup & Replication version?**
A: `Get-VBRBackupServerInfo` in Veeam PowerShell returns the backup server name, build and patch level ([cmdlet reference](https://helpcenter.veeam.com/docs/vbr/powershell/get-vbrbackupserverinfo.html)).

## Configuration

**Q: What is the difference between SOBR and a simple repository, and when to use each?**
A: Scale-Out Backup Repository (SOBR) spans multiple extents and supports capacity tier offload to object storage. Use SOBR for large environments. Simple repositories suit small setups or dedicated extents within a SOBR.

**Q: How do I enable immutability on a Linux hardened repository?**
A: During repository configuration, select 'Make recent backups immutable for X days'. The Linux machine needs local or remotely attached block storage (not NFS/SMB) with a file system that supports immutable files and extended attributes (XFS recommended); the backup directory must be owned by the connecting account with 0700 permissions; only forward incremental with active or synthetic fulls is supported. A Veeam Infrastructure Appliance hardened repository uses certificate-based authentication, not SSH. See [Requirements and Limitations](https://helpcenter.veeam.com/docs/vbr/userguide/hardened_repository_limitations.html).

## Operations

**Q: How do I perform a rolling upgrade of Veeam proxies without disrupting jobs?**
A: Upgrade VBR server first. Then upgrade proxies via VBR Console → Backup Infrastructure → right-click proxy → Upgrade. VBR will drain jobs from the proxy before upgrading. Upgrade one proxy at a time.

**Q: What is the correct procedure to add a new backup proxy?**
A: In VBR Console, go to Backup Infrastructure → Backup Proxies → Add VMware Backup Proxy. Provide the server credentials. Set transport mode (Direct SAN, HotAdd, or NBD). Assign to backup jobs.

## Troubleshooting

**Q: Job shows 'Warning: Backup file is located on the same datastore as the processed VM'. What does it mean?**
A: The target repository is on the same datastore as source VMs. This reduces resilience and can cause storage contention. Move the repository to a separate storage device.

**Q: Synthetic full backup takes much longer than expected — where do I start?**
A: Check repository disk I/O (synthetic full reads all increments). Consider switching to Active Full if repository IOPS are a bottleneck.

## Backup and Recovery

**Q: How often should I run SureBackup verification?**
A: Weekly for critical VMs, monthly for non-critical. SureBackup uses an isolated virtual lab — it does not affect production. Results are emailed and logged in VBR reports.

**Q: Can I restore a single file from a VM backup without restoring the full VM?**
A: Yes — use Instant File-Level Recovery (FLR). In VBR Console, right-click the restore point → Restore Guest Files. Supports Windows, Linux (via helper appliance), and application-aware extracts.

## See Also

- [Veeam Backup & Replication Operations](index.md)
- [Veeam Backup & Replication Troubleshooting](../../troubleshooting/)
