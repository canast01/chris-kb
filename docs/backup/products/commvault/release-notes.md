---
tags:
  - commvault
description: "Version history and release notes for Commvault."
---
# Commvault — Release Notes

*Applies to: Commvault 11.36 / 11.40 / 11.44 LTS and 11.46 Innovation (supported releases as of November 2026)*

<div class="kb-summary">
Version history and release notes for Commvault.
</div>

![Release Notes](../../../assets/commvault-release-notes.svg)

## Version History

Commvault now ships two release types: **Long-term support (LTS)** releases (annual, 2.5-year
lifespan, monthly bug-fix maintenance releases for the first 2 years) and **Innovation** releases
(monthly, 2-month lifespan, new enhancements). For customers on 11.42 or older, Commvault
recommends moving to LTS 11.44. Commvault recommends installing the latest maintenance release
within 2 weeks of its release.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 11.46 | 2026-07-15 | Innovation release; latest maintenance release 11.46.50 (November 2026) | [Commvault releases](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html) |
| 11.44 | 2026-06-15 | Long-term support; latest MR 11.44.30 (2026-11-03); end of life 2028-12-15 | [Commvault releases](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html) |
| 11.42 | — | Common Criteria certified; Commvault recommends moving to LTS 11.44 | [Commvault releases](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html) |
| 11.40 | 2025-06-15 | Long-term support; latest MR 11.40.83 (2026-11-03); end of life 2027-12-15 | [Commvault releases](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html) |
| 11.36 | 2024-08-15 | Long-term support; latest MR 11.36.130 (2026-11-03); end of life 2027-06-15 | [Commvault releases](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html) |
| 11.32 | — | Platform Release 2023E; deprecated, end of life 2026-06-15 | [Deprecated releases](https://documentation.commvault.com/11.46/software/deprecated_releases.html) |
| 11.34 | — | Platform Release 2024; deprecated, end of life 2024-12-15 | [Deprecated releases](https://documentation.commvault.com/11.46/software/deprecated_releases.html) |
| 11.28 | — | Platform Release 2022E; deprecated, end of life 2025-06-15 | [Deprecated releases](https://documentation.commvault.com/11.46/software/deprecated_releases.html) |
| 11.24 | — | Feature Release 11.24; deprecated, end of life 2024-06-15 | [Deprecated releases](https://documentation.commvault.com/11.46/software/deprecated_releases.html) |

Metallic, Commvault's SaaS offering, became part of **Commvault Cloud** in November 2023
([Commvault blog](https://www.commvault.com/blogs/commvault-cloud-saas-protection)).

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
