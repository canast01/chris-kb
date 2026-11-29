---
tags:
  - troubleshooting
  - netbackup
  - backup
  - known-issues
description: "Catalog of known NetBackup bugs, error codes, and workarounds covering backup policies, media servers, and VMware integration."
---
# Cohesity NetBackup — Known Issues and Error Codes

<div class="kb-summary">
Catalog of known NetBackup bugs, error codes, and workarounds covering backup policies, media servers, and VMware integration.

*Applies to: NetBackup 11.x*
</div>
![Cohesity NetBackup — Known Issues and Error Codes](../../../../assets/backup-netbackup-troubleshooting-known-issues.svg)





```d2
direction: down

symptom: Identify Symptom {shape: diamond}
common_error_codes: "Common Error Codes" {shape: rectangle}
vmware_integration: "VMware Integration" {shape: rectangle}
dd_boost: "DD Boost" {shape: rectangle}
certificates_nbu_8x: "Certificates (NBU 8.x+)" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> common_error_codes: investigate
symptom -> vmware_integration: investigate
symptom -> dd_boost: investigate
symptom -> certificates_nbu_8x: investigate
common_error_codes -> resolution
vmware_integration -> resolution
dd_boost -> resolution
certificates_nbu_8x -> resolution
```

## Before you begin

- NetBackup status codes are documented in the [NetBackup Status Codes Reference Guide](https://docs.cohesity.com/docs/netbackup/11.2.0.1/44037985-173488551-0); `bperror -S <code> -r` prints the message and recommended action.
- Run `bpgetconfig` on master server and clients to verify connectivity.
- `nbcertcmd` manages certificate operations in NetBackup 8.x+ (mandatory web certificate).

## Common Error Codes

| Error Code | Description | Cause | Fix |
|---|---|---|---|
| Status 96 | `unable to allocate new media for backup, storage unit has none available` | No usable media in the volume pool / storage unit | Add or free media in the pool (check scratch pool, expired and frozen media) |
| Status 58 | `can't connect to client` | Client not reachable on port 1556 (PBX) | Verify TCP 1556 from media server to client; check client NBU service |
| Status 2074 | `Disk volume is down` | Disk volume in the disk pool is DOWN | Check the volume with `nbdevquery -listdv -stype <type> -U`; fix the storage, then bring it up with `nbdevconfig -changestate -stype <type> -dp <pool> -dv <volume> -state UP` |
| Status 196 | `client backup was not attempted because backup window closed` | Job window too short for data size | Extend backup window; or reduce client data size |
| Status 25 | `cannot connect on socket` | NetBackup services not running on the client, or port blocked | Start the NetBackup client services; verify with `bptestbpcd -client <client>` |

## VMware Integration

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| VMware policy backup fails: `Snapshot error` | NBU 10.x, 11.x | ESXi host cannot create snapshot during backup window | Check vCenter events for snapshot failure reason; reduce concurrent VMware jobs | N/A |
| `Discovery failed` for VMware policy | NBU 10.x, 11.x | vCenter credentials invalid or vCenter not reachable | Update vCenter credentials in NetBackup → Credentials → VMware | N/A |

## DD Boost

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| DD Boost backup failing: `Network error` | NBU 10.x, 11.x | TCP 2052 blocked between NBU media server and Data Domain | Verify TCP 2052 open from all media servers to Data Domain | N/A |
| AIR (Auto Image Replication) not replicating | NBU 10.x, 11.x | Target domain not reachable via port 1556 | Verify TCP 1556 between source and destination NBU master servers | N/A |

## Certificates (NBU 8.x+)

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| Client shows `Certificate error` — not connecting to master | NBU 8.x+ | Host ID-based certificate expired or not enrolled | Re-issue the host ID certificate: `nbcertcmd -getCertificate -server <primary> -force` (a token may be required) | N/A |

## See also

- [NetBackup — Common Issues](../common-issues/)
- [Dell Data Domain — Known Issues](../../../../storage/products/dell/data-domain/troubleshooting/known-issues.md)
