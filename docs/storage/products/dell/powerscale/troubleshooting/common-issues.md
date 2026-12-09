---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Dell PowerScale common issues: NFS and SMB access, permissions, quotas, capacity, SyncIQ, performance and drives, with read-only isi checks from Dell's OneFS 9.13 guides."
---
# PowerScale — Common Issues

<div class="kb-summary">
Common Dell PowerScale (OneFS) problems and safe first checks with read-only isi commands from Dell's OneFS 9.13 guides: clients that can't connect, permissions, quotas, capacity, SyncIQ failures, slow performance and drive faults.

*Applies to: PowerScale (Isilon) 9.x*
</div>

![PowerScale — Common Issues](../../../../../assets/storage-dell-powerscale-troubleshooting-common-issues.svg)

## Before you begin

<!-- b1-ps -->
Commands come from Dell's **PowerScale OneFS 9.13 CLI Command Reference**, and only read information. Fixes that change
the cluster need an approved change and the [safety steps](../operations/procedures.md#before-any-powerscale-change).

## Quick Reference

| Symptom | First checks | Notes |
|---|---|---|
| NFS client can't mount | `isi nfs exports list --zone <zone>`, `isi network pools list` | Check the export's clients and the zone the client connects to |
| SMB user can't open a share | `isi smb shares view <share> --zone <zone>`, `isi auth mapping token <user> --zone <zone>` | Compare share and file permissions with the user's token |
| Users can't sign in | `isi auth status`, `isi auth ads list` | Check the provider is online and time is in sync |
| Writes fail with "disk full" in one directory | `isi quota quotas list --exceeded` | A hard quota may have been reached |
| Cluster filling up | `isi storagepool list`, `isi snapshot snapshots list` | Snapshots can hold a lot of space |
| SyncIQ policy failed | `isi sync reports list`, `isi sync jobs list` | Read the report's errors; don't run recovery steps yet |
| Slow performance | `isi statistics system`, `isi statistics client`, `isi job status` | Background jobs can use a lot of resources |
| Drive fault | `isi devices drive list --node-lnn all`, `isi event groups list` | Contact Dell Support before removing anything |

## Before You Escalate

Collect the output listed in [Escalation](escalation.md) and the time the problem started.

## Verify resolution

- The symptom has stopped for the affected users
- `isi event groups list` shows no new related events

---

## See also

- [Powerscale — Diagnostics](../diagnostics/)
- [Powerscale — Escalation](../escalation/)
- [Powerscale — Health Checks](../../operations/health-checks/)
