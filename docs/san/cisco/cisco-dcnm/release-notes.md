---
tags:
  - san
description: "Version history and release notes for Cisco DCNM."
---
# Cisco DCNM — Release Notes

*Applies to: Cisco MDS / NX-OS*

<div class="kb-summary">
Version history and release notes for Cisco DCNM.
</div>

![Release Notes](../../../assets/cisco-dcnm-release-notes.svg)

## Version History

!!! danger "DCNM is no longer supported"
    Cisco support ended on **April 30, 2026** for DCNM [11.5(1)-11.5(4)](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html), and on
    **October 31, 2025** for [11.0-11.4](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-manager-11-0x-11-4x-eol.html). Cisco names Nexus Dashboard Fabric
    Controller (NDFC) as the replacement. Plan your move, and use these pages only to run
    DCNM until then.

Checked against Cisco on 2026-11-29. **There was no DCNM 12.** Version 12 is NDFC, which Cisco [released on September 28, 2021](https://www.cisco.com/c/en/us/support/cloud-systems-management/prime-data-center-network-manager/series.html).

| Version | Support ended | Summary | Notes |
|---------|---------------|---------|-------|
| 11.5(1)-11.5(4) | 2026-04-30 | Last DCNM releases | [Cisco notice](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html) |
| 11.0-11.4 | 2025-10-31 | Earlier DCNM 11 releases | [Cisco notice](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-manager-11-0x-11-4x-eol.html) |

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
