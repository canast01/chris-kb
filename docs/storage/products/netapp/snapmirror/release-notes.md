---
tags:
  - netapp
description: "Version history and release notes for NetApp SnapMirror."
---
# NetApp SnapMirror — Release Notes

*Applies to: NetApp ONTAP 9.x · SnapMirror*

<div class="kb-summary">
Version history and release notes for NetApp SnapMirror.
</div>

![Release Notes](../../../../assets/snapmirror-release-notes.svg)

## Version History

This list covers only some changes, not every release. The old table's unverified dates
and features were removed.

| ONTAP version | Change |
|---|---|
| 9.20.1 | Some async relationships can send data over Fibre Channel |
| 9.19.1 | Active sync supports NAS |
| 9.15.1 | Active sync replaces the name SM-BC, and adds symmetric active/active protection |
| 9.14.1 | System Manager can test failover with a clone |
| 9.12.1 | Type `DP` relationships are no longer supported, so convert them **before** you upgrade |
| 9.6 | New cluster peer connections are encrypted by default |

Sources: [Fibre Channel](https://docs.netapp.com/us-en/ontap/data-protection/create-replication-relationship-task.html),
[active sync requirements](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/prerequisites-reference.html) and
[setup](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/protect-task.html),
[test failover](https://docs.netapp.com/us-en/ontap/data-protection/create-delete-snapmirror-failover-test-task.html),
[DP conversion](https://docs.netapp.com/us-en/ontap/data-protection/convert-snapmirror-version-flexible-task.html),
[encryption](https://docs.netapp.com/us-en/ontap/peering/enable-cluster-peering-encryption-existing-task.html)

## Key Terminology

**Major Version**
: A release containing significant new features or architectural changes; may require additional planning and testing.

**Patch Release**
: A targeted fix release that addresses bugs or security issues within a major/minor version.

**EOL (End of Life)**
: Date after which the vendor no longer provides updates, security patches, or technical support.

**Upgrade Path**
: The supported sequence of versions a system must traverse to reach a target version (some versions cannot be skipped).

## Upgrade Path

Review the vendor's official upgrade documentation and compatibility matrix before beginning any version change. Validate that all dependent components (OS, drivers, integration plugins) support the target version. Perform upgrades in a staged approach: dev/test environment first, then production. Capture a snapshot or backup immediately prior to the upgrade window. After the upgrade, run post-validation health checks and confirm all services are operating normally.
