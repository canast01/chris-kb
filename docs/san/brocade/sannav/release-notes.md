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

## Upgrade Path

Steps, order and checks: [Install and Upgrade](operations/install-upgrade.md).
