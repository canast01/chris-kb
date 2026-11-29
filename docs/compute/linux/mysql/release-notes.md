---
tags:
  - linux
description: "Version history and release notes for MySQL."
---
# MySQL — Release Notes

*Applies to: Linux · MySQL 8.x*

<div class="kb-summary">
Version history and release notes for MySQL.
</div>

![Release Notes](../../../assets/mysql-release-notes.svg)

## Version History

Checked against MySQL's release notes on 2026-11-29. MySQL 8.0 moved to Oracle Sustaining Support on April 21, 2026. Oracle recommends upgrading to 8.4 LTS or 9.7 LTS ([notice](https://www.mysql.com/support/eol-notice.html)).

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 9.7.4.1 | 2026-11-24 | Latest 9.7 LTS release | [Release notes](https://dev.mysql.com/doc/relnotes/mysql/9.7/en/) |
| 9.7.0 | 2026-04-21 | First 9.7 LTS release | [Release notes](https://dev.mysql.com/doc/relnotes/mysql/9.7/en/) |
| 8.4.13.1 | 2026-11-24 | Latest 8.4 LTS release | [Release notes](https://dev.mysql.com/doc/relnotes/mysql/8.4/en/) |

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
