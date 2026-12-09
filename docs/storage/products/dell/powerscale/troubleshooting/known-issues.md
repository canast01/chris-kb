---
tags:
  - troubleshooting
  - powerscale
  - dell
  - known-issues
description: "Dell PowerScale OneFS known issues: where to find them in Dell's release notes and knowledge base, and the few cautions stated in Dell's OneFS 9.13 guide."
---
# Dell PowerScale (Isilon) — Known Issues and Error Codes

<div class="kb-summary">
Where to find known issues for Dell PowerScale OneFS. Earlier entries on this page couldn't be traced to Dell's documents and have been removed; Dell's release notes and knowledge base are the source for known issues and fixes.

*Applies to: OneFS 9.x*
</div>

![Dell PowerScale (Isilon) — Known Issues and Error Codes](../../../../../assets/storage-dell-powerscale-troubleshooting-known-issues.svg)

## Before you begin

<!-- b1-ps -->
The known issues earlier on this page, with their causes and fixes, couldn't be traced to Dell's documents, so they've
been removed. Some of their fixes would have changed the cluster in ways Dell doesn't describe.

## Cautions From Dell's OneFS 9.13 Guide

| Topic | What the guide says |
|---|---|
| SnapRevert | May fail if clients have open file handles on the path (Dell KB 000066739) |
| SyncIQ failback | `resync-prep` reverts writes made on the primary since failover; snapshot the source first if they must be kept |
| SyncIQ TLS | Details of TLS authentication failures are in `/var/log/messages` on both clusters |
| Self-encrypting drives | With external key management, drives stay locked while the key server can't be reached |

## Where to Find Known Issues

- The **release notes** for your OneFS version on Dell Support list known issues and fixes.
- Search **Dell's knowledge base** for the exact error message or event.
- Check the target version's release notes before an upgrade.

---

## See also

- [Dell PowerScale — Common Issues](../common-issues/)
- [Superna Eyeglass — Known Issues](../../../netapp/superna-eyeglass/troubleshooting/known-issues.md)
