---
tags:
  - windows
description: "Version history and release notes for SQL Server."
---
# SQL Server — Release Notes

*Applies to: Windows Server 2022 · SQL Server*

<div class="kb-summary">
Version history and release notes for SQL Server.
</div>

![Release Notes](../../../assets/sql-server-release-notes.svg)

## Version History

Checked against Microsoft on 2026-11-29. "Released" is the date of the update shown, unless noted.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| SQL Server 2025 CU11 | 2026-11 | Build 17.0.5065.9 | [Latest updates](https://learn.microsoft.com/en-us/troubleshoot/sql/releases/download-and-install-latest-updates) |
| SQL Server 2022 CU28 | 2026-11 | Build 16.0.4325.4 | [Latest updates](https://learn.microsoft.com/en-us/troubleshoot/sql/releases/download-and-install-latest-updates) |
| SQL Server 2019 CU32 + GDR | 2026-11 | Build 15.0.4510.2 | [Latest updates](https://learn.microsoft.com/en-us/troubleshoot/sql/releases/download-and-install-latest-updates) |
| SQL Server 2016 | 2016-06-01 (first release) | **Extended support ended July 2026.** Extended Security Updates are available | [Lifecycle](https://learn.microsoft.com/en-us/lifecycle/products/sql-server-2016) |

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
