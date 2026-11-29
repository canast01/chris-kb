---
tags:
  - san
description: "Version history and release notes for Brocade SANnav."
---
# Brocade SANnav — Release Notes

*Applies to: Brocade FOS 9.x*

<div class="kb-summary">
Version history and release notes for Brocade SANnav.
</div>

![Release Notes](../../../assets/sannav-release-notes.svg)

## Version History

Checked against Broadcom on 2026-11-29. Versions without a verified date were removed.

!!! danger "Check your upgrade path first"
    - **2.4.0, 2.4.0a and earlier:** go to 3.0.0 first, then 3.0.1.
    - **2.4.0b, and 2.4.0x patches released after 3.0.0:** can't go to 3.0.0.
      They can't go to 3.0.1 either.
    - **2.4.0x or 3.0.0x patches released after 3.0.1:** can't go to 3.0.1.
    - Check this **before you install a patch**. Broadcom says future releases will
      include guidance for these versions.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 3.0.1 | 2026-03-26 | `sannavcc` no longer needs options. The OVA uses Rocky Linux 9.7, with SELinux enforced on new installs | [Release notes](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes) |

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
