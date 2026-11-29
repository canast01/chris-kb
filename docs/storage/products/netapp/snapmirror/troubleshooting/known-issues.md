---
tags:
  - troubleshooting
  - snapmirror
  - netapp
  - known-issues
description: "How to find known SnapMirror bugs, and checks for common connection, snapshot and cloud errors."
---
# NetApp SnapMirror — Known Issues and Error Codes

<div class="kb-summary">
How to find known SnapMirror bugs, and checks for common connection, snapshot and cloud errors.

*Applies to: ONTAP 9.x SnapMirror / SnapVault / Cloud*
</div>
![NetApp SnapMirror — Known Issues and Error Codes](../../../../../assets/storage-netapp-snapmirror-troubleshooting-known-issues.svg)

## Before you begin

This page isn't a bug list. For known bugs and fixed releases, check NetApp's support site
for your exact ONTAP version. Fixed versions aren't listed here because they haven't been
verified.

## Relationship Errors

| Problem | What to do |
|---|---|
| The source can't be reached | Check cluster peer health, and TCP 11104 and 11105 between the intercluster LIFs. Don't delete or recreate the peer relationship just to clear an error, because other relationships may use it |
| The common snapshot is missing | Resync **can't create one**, and will fail. Keep both copies and ask NetApp Support before you initialize again, because that copies everything |
| The first copy stopped partway | Look for a checkpoint in `snapmirror show -instance`. If there is one, the next transfer continues from it. **It may not restart by itself** after a node reboot or takeover |

## SnapMirror to Cloud

Check NetApp's
[cloud requirements](https://docs.netapp.com/us-en/ontap/data-protection/cloud-backup-with-snapmirror-task.html).
Don't type access keys in commands. The old `snapmirror cloud target modify` command isn't
in NetApp's command reference.

For other problems, see [Common Issues](../common-issues/).

---

## See also

- [NetApp SnapMirror — Common Issues](../common-issues/)
- [NetApp ONTAP — Known Issues](../../ontap/troubleshooting/known-issues.md)
- [NetApp SnapCenter — Known Issues](../../snapcenter/troubleshooting/known-issues.md)
