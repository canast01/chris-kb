---
tags:
  - netbackup
description: "Version history and release notes for Cohesity NetBackup (formerly Veritas NetBackup)."
---
# Cohesity NetBackup — Release Notes

*Applies to: NetBackup 10.0–11.2.0.1*

<div class="kb-summary">
Version history and release notes for Cohesity NetBackup (formerly Veritas NetBackup).
</div>

![Release Notes](../../../assets/netbackup-release-notes.svg)

## Version History

GA and end-of-support dates are from the SORT end-of-support-life matrix (product "NetBackup - Enterprise Server"). NetBackup is now a Cohesity product; release notes for the current release are at [docs.cohesity.com](https://docs.cohesity.com/docs/netbackup/11.2.0.1/103228346-173151032-0).

| Version | Released (GA) | End of Support Life (EOSL) | Source |
|---------|----------|---------|-------|
| 11.2.0.1 | 2026-09-08 | To be determined (SORT) | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 11.2 | 2026-05-28 | 2029-05-28 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 11.1.0.2 | 2026-02-23 | 2031-11-24 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 11.1 | 2025-11-24 | 2028-11-24 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 11.0.0.1 | 2025-08-12 | 2031-03-18 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 11.0 | 2025-03-18 | 2028-03-18 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.5.0.1 | 2025-01-22 | 2030-09-30 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.5 | 2024-09-30 | 2027-09-30 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.4.0.1 | 2024-06-17 | 2030-03-27 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.4 | 2024-03-27 | 2027-03-27 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.3.0.1 | 2024-01-15 | 2029-10-23 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.3 | 2023-10-23 | 2026-10-23 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.2.0.1 | 2023-06-19 | 2029-03-31 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.2 | 2023-03-31 | 2026-03-31 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.1.1 | 2022-12-19 | 2028-09-08 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.1 | 2022-09-08 | 2025-09-08 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.0.0.1 | 2022-06-27 | 2028-03-28 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.0 | 2022-03-28 | 2025-03-28 | [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) |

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
