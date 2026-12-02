---
tags:
  - dell
description: "Version history and release notes for Dell PowerMax."
---
# Dell PowerMax — Release Notes

*Applies to: Dell PowerMax · VMAX*

<div class="kb-summary">
Version history and release notes for Dell PowerMax.
</div>

![Release Notes](../../../../assets/powermax-release-notes.svg)

## Version History

| Version | Released | Source |
|---------|----------|--------|
| PowerMaxOS 10.5 | November 2026 | [Dell PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos) |
| PowerMaxOS 10.4 | April 2026 | [Dell PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos) |
| PowerMaxOS 10.3 | October 2025 | [Dell PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos) |
| PowerMaxOS 10.2 | October 2024 | [Dell PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos) |
| PowerMaxOS 10.1 | October 2023 | [Dell PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos) |
| PowerMaxOS 10.0 | July 2022 | [Dell PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos) |

Solutions Enabler and Unisphere for PowerMax have matching releases (10.5 with 10.5). PowerMax 2000 and 8000 run
PowerMaxOS 5978, a separate release line. Source: [Dell PowerMax Info Hub (KB 000189115)](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). Read each release's notes for its changes.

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
