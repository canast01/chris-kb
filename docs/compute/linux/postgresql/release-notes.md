---
tags:
  - linux
description: "Version history and release notes for PostgreSQL."
---
# PostgreSQL — Release Notes

*Applies to: Linux · PostgreSQL 16.x*

<div class="kb-summary">
Version history and release notes for PostgreSQL.
</div>

![Release Notes](../../../assets/postgresql-release-notes.svg)

## Version History

Checked against postgresql.org on 2026-11-29. The latest minor release is in brackets. "Released" is the date of the major version.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 19 (19.0) | 2026-11-19 | Supported until November 19, 2031 | [Versioning](https://www.postgresql.org/support/versioning/) |
| 18 (18.7) | 2025-09-25 | Supported until November 14, 2030 | [Versioning](https://www.postgresql.org/support/versioning/) |
| 17 (17.12) | 2024-09-26 | Supported until November 8, 2029 | [Versioning](https://www.postgresql.org/support/versioning/) |
| 16 (16.16) | 2023-09-14 | Supported until November 9, 2028 | [Versioning](https://www.postgresql.org/support/versioning/) |
| 15 (15.20) | 2022-10-13 | Supported until November 11, 2027 | [Versioning](https://www.postgresql.org/support/versioning/) |
| 14 (14.25) | 2021-09-30 | **Unsupported** since November 12, 2026 | [Versioning](https://www.postgresql.org/support/versioning/) |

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
