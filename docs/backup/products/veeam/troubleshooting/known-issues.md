---
tags:
  - troubleshooting
  - veeam
  - backup
  - known-issues
description: "Catalog of known Veeam bugs, error codes, and workarounds covering backup jobs, restore operations, and VMware integration."
---
# Veeam Backup & Replication — Known Issues and Error Codes

<div class="kb-summary">
Catalog of known Veeam bugs, error codes, and workarounds covering backup jobs, restore operations, and VMware integration.

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*
</div>
![Veeam Backup & Replication — Known Issues and Error Codes](../../../../assets/backup-veeam-troubleshooting-known-issues.svg)





```d2
direction: down

symptom: Identify Symptom {shape: diamond}
vmware_backup: "VMware Backup" {shape: rectangle}
restore: "Restore" {shape: rectangle}
scaleout_backup_repository_sobr: "Scale-Out Backup Repository (SOBR)" {shape: rectangle}
ports: "Ports" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> vmware_backup: investigate
symptom -> restore: investigate
symptom -> scaleout_backup_repository_sobr: investigate
symptom -> ports: investigate
vmware_backup -> resolution
restore -> resolution
scaleout_backup_repository_sobr -> resolution
ports -> resolution
```

## Before you begin

- Veeam job errors appear in the job session details — double-click the session for step-by-step log.
- Veeam KB articles at `veeam.com/kb` by error code.
- Most VMware backup failures are VSS/snapshot issues on the guest or transport mode problems.

## VMware Backup

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| `Failed to create snapshot` on VM | Veeam v12.x | Existing snapshots on VM or consolidation required | Consolidate VM snapshots in vCenter; remove Veeam helper snapshots if orphaned | N/A |
| `An error occurred while consolidating disks` | Veeam v12.x | vCenter disk consolidation failing post-backup (VMDK lock) | Manually consolidate in vCenter; check ESXi host for locked VMDK | N/A |
| `Unable to truncate SQL logs` (app-aware processing) | Veeam v12.x | VSS writer failing on SQL Server in guest | Check VSS writer state in guest: `vssadmin list writers`; restart failing VSS writer service | N/A |
| Backup job switches to Network mode (unexpectedly slow) | Veeam v12.x | Hot-add or Direct storage access failing; automatic failover to Network mode | Check proxy VM disk access or vCenter permissions; in proxy settings clear **Failover to network mode if primary mode fails, or is unavailable** to make the job fail instead (Network mode is still used if no other mode can process the data) | N/A |

## Restore

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| Instant Recovery VM shows `inaccessible` in vCenter | Veeam v12.x | vPower NFS datastore on the mount server not reachable from the ESXi host | Check the Veeam vPower NFS Service (`VeeamNFSSvc`) on the mount server and the vPower NFS ports (TCP/UDP 111, mount port 1058+ or 1063+) from ESXi | N/A |
| `Cannot restore — backup file is corrupted` | Veeam v12.x | Repository storage I/O error during backup write | Check the backup file with Veeam Backup Validator ([docs](https://helpcenter.veeam.com/docs/vbr/userguide/backup_validator.html)); use earlier restore point if available | N/A |

## Scale-Out Backup Repository (SOBR)

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| Capacity tier offload stuck | Veeam v12.x | S3 endpoint unreachable (port 443) | Verify TCP 443 from VBR server to S3 endpoint; check S3 credentials in SOBR settings | N/A |

## Ports

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| Data mover connection timeout | Veeam v12.x | TCP 6162 / 2500–3300 blocked between proxy and repository | Open TCP 6162 and 2500–3300 (failover) between Veeam proxies and repositories ([Ports](https://helpcenter.veeam.com/docs/vbr/userguide/used_ports.html)) | N/A |

## See also

- [Veeam — Common Issues](../common-issues/)
- [Dell Data Domain — Known Issues](../../../../storage/products/dell/data-domain/troubleshooting/known-issues.md)
