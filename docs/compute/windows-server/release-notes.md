---
tags:
  - windows
description: "Version history and release notes for Windows Server."
---
# Windows Server — Release Notes

*Applies to: Windows Server 2019 / 2022*

<div class="kb-summary">
Version history and release notes for Windows Server.
</div>

![Release Notes](../../assets/windows-server-release-notes.svg)

## Version History

Checked against Microsoft on 2026-11-29.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| Windows Server 2025 | 2024-11-01 | Build 26100.33828 (2026-11-13). Mainstream support ends 2029-11-13; extended support ends 2034-11-14 | [Release info](https://learn.microsoft.com/en-us/windows-server/get-started/windows-server-release-info) |
| Windows Server 2022 | 2021-08-18 | Build 20348.5873 (2026-11-13). Mainstream support has ended; extended support ends 2031-10-14 | [Release info](https://learn.microsoft.com/en-us/windows-server/get-started/windows-server-release-info) |
| Windows Server 2019 | 2018-11-13 | Build 17763.9488 (2026-11-13). Mainstream support has ended; extended support ends 2029-01-09 | [Release info](https://learn.microsoft.com/en-us/windows-server/get-started/windows-server-release-info) |
| Windows Server 2016 | 2016-08-02 | Build 14393.9688 (2026-11-10). **Extended support ends 2027-01-12: plan upgrades now** | [Release info](https://learn.microsoft.com/en-us/windows-server/get-started/windows-server-release-info) |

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
