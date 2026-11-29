---
tags:
  - troubleshooting
  - snapcenter
  - netapp
  - known-issues
description: "How to find known SnapCenter bugs and check common problems."
---
# NetApp SnapCenter — Known Issues and Error Codes

<div class="kb-summary">
How to find known SnapCenter bugs and check common problems.

*Applies to: NetApp SnapCenter 6.2*
</div>
![NetApp SnapCenter — Known Issues and Error Codes](../../../../../assets/storage-netapp-snapcenter-troubleshooting-known-issues.svg)

## Before you begin

This isn't a bug list. Check NetApp's support site for your exact server, plug-in, ONTAP and
application versions. Fixed versions aren't listed here because they haven't been verified.
See [NetApp's release notes](https://docs.netapp.com/us-en/snapcenter/release-notes/release-notes.html). You need to sign in to
NetApp to see the full list of known issues.

## Check these first

| Problem | What to do |
|---|---|
| A plug-in installation failed | Check its requirements, sign-in details and [install ports](../../architecture/ports/). Windows remote installs need TCP 135, 445 and 49152–65535 |
| Plug-ins don't match after an upgrade | Check [NetApp's upgrade table](https://docs.netapp.com/us-en/snapcenter/release-notes/upgrade-path.html). If the server runs 6.2, its plug-ins must too |
| A scheduled job didn't run | Check the schedule, whether the host is in maintenance mode, and any limit on how many jobs can run at once |
| A snapshot is missing | Check other recovery points, retention and secondary copies. Don't delete more snapshots or clean up the catalog until you know why |

For other problems, see [Common Issues](../common-issues/).

---

## See also

- [NetApp SnapCenter — Common Issues](../common-issues/)
- [NetApp ONTAP — Known Issues](../../ontap/troubleshooting/known-issues.md)
