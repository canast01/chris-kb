---
tags:
  - veeam
description: "Version history and release notes for Veeam Backup & Replication."
---
# Veeam Backup & Replication — Release Notes

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*

<div class="kb-summary">
Version history and release notes for Veeam Backup & Replication.
</div>

![Release Notes](../../../assets/veeam-release-notes.svg)

## Version History

Source: Veeam KB2680, "Build Numbers and Versions of Veeam Backup & Replication" — <https://www.veeam.com/kb2680> (checked 2026-11-26).

| Version | Build | Released | Source |
|---------|-------|----------|--------|
| 13.1.2 | 13.1.2.57 | 2026-10-27 | [KB2680](https://www.veeam.com/kb2680) |
| 13.1.1 | 13.1.1.18 | 2026-08-13 | [KB2680](https://www.veeam.com/kb2680) |
| 13.1 | 13.1.0.411 | 2026-07-29 | [KB2680](https://www.veeam.com/kb2680) |
| 13.0.3 | 13.0.3.63 | 2026-08-25 | [KB2680](https://www.veeam.com/kb2680) |
| 13.0.2 | 13.0.2.29 | 2026-05-27 | [KB2680](https://www.veeam.com/kb2680) |
| 13.0.1 | 13.0.1.180 | 2025-11-19 | [KB2680](https://www.veeam.com/kb2680) |
| 13 (Veeam Software Appliance) | 13.0.0.4967 | 2025-09-03 | [KB2680](https://www.veeam.com/kb2680) |
| 12.3.2 P4 | 12.3.2.4934 | 2026-09-29 | [KB2680](https://www.veeam.com/kb2680) |
| 12.3.2 | 12.3.2.3617 | 2025-06-17 | [KB2680](https://www.veeam.com/kb2680) |
| 12.3.1 | 12.3.1.1139 | 2025-03-19 | [KB2680](https://www.veeam.com/kb2680) |
| 12.3 | 12.3.0.310 | 2024-12-03 | [KB2680](https://www.veeam.com/kb2680) |
| 12.2 | 12.2.0.334 | 2024-08-28 | [KB2680](https://www.veeam.com/kb2680) |
| 12.1.2 | 12.1.2.172 | 2024-05-21 | [KB2680](https://www.veeam.com/kb2680) |
| 12.1 | 12.1.0.2131 | 2023-12-05 | [KB2680](https://www.veeam.com/kb2680) |
| 12 GA | 12.0.0.1420 | 2023-02-14 | [KB2680](https://www.veeam.com/kb2680) |
| 11a GA | 11.0.1.1261 | 2021-10-07 | [KB2680](https://www.veeam.com/kb2680) |
| 11 GA | 11.0.0.837 | 2021-02-24 | [KB2680](https://www.veeam.com/kb2680) |

Intermediate patch builds (for example 13.0.1 P1/P2 and 12.3.2 P1–P3) are listed in KB2680.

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
