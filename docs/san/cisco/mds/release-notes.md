---
tags:
  - san
description: "Version history and release notes for Cisco MDS."
---
# Cisco MDS — Release Notes

*Applies to: Cisco MDS / NX-OS*

<div class="kb-summary">
Version history and release notes for Cisco MDS.
</div>

![Release Notes](../../../assets/mds-release-notes.svg)

## Version History

Checked against Cisco on 2026-11-29. Versions without a verified date were removed. **The newest release isn't always the recommended one**, so check Cisco's recommended releases for your switch.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 9.4(5a) | 2026-09-01 | Newest release on Cisco's list when last checked (2026-11-25) | [Release notes](https://www.cisco.com/c/en/us/support/storage-networking/mds-9000-nx-os-san-os-software/products-release-notes-list.html) |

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
