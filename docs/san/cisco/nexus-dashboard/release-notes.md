---
tags:
  - san
description: "Version history and release notes for Cisco Nexus Dashboard."
---
# Cisco Nexus Dashboard — Release Notes

*Applies to: Cisco MDS / NX-OS*

<div class="kb-summary">
Version history and release notes for Cisco Nexus Dashboard.
</div>

![Release Notes](../../../assets/nexus-dashboard-release-notes.svg)

## Version History

Checked against Cisco on 2026-11-29. Releases with unverified dates were removed. **From 4.1.1, Nexus Dashboard and its services are one product.** Many pages in this section were written for 3.x, so check the steps against your version.

| Version | Docs updated | Summary | Notes |
|---------|--------------|---------|-------|
| 4.3.1 | 2026-08-22 | Restoring a backup now changes the cluster's name to match it. Known issue with `acs reboot clean` (CSCwt42224) | [Release notes](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/release-notes/cisco-nexus-dashboard-release-notes-431.html) |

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
