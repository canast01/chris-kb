---
tags:
  - dell
description: "Dell VPLEX GeoSynchrony release and support status from the 6.2 SP2 P1 release notes: current release, end of service support and end of service life dates."
---
# Dell VPLEX — Release Notes

*Applies to: Dell EMC Storage*

<div class="kb-summary">
Version history and release notes for Dell VPLEX.
</div>

![Release Notes](../../../../assets/vplex-release-notes.svg)

## Before you begin

Facts come from Dell's **VPLEX GeoSynchrony 6.2 Service Pack 2 Patch 1 Release Notes** (Rev. A00, July 2026) and
the **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide**. Check Dell's support site for anything newer.

## Version History

Source: [Dell Support — VPLEX GeoSynchrony 6.2 SP2 P1 release notes](https://www.dell.com/support)

| Version | Status in the release notes |
|---|---|
| 6.2 SP2 Patch 1 (6.2.2.1.0.40) | Current release, July 2026 (release notes on [Dell Online Support](https://www.dell.com/support/home)) |
| 6.2 SP1 | End of service support (EOSS) July 31, 2029 |
| 6.2 Patch 7 | EOSS July 31, 2025 |
| 6.2 Patch 5 and 6 | EOSS January 31, 2025 |
| 6.2 Patch 4 | EOSS February 29, 2024 |
| 6.2 Patch 3 | EOSS May 31, 2023 |
| 6.2.0.0 | EOSS January 31, 2023 |
| 6.1.x | EOSS August 31, 2021 |
| 6.0.x | EOSS August 31, 2021 |
| 5.5.x | EOSS February 28, 2021 |

The release notes also say that 5.5.x, 6.0.x, 6.1.x and 6.2 P0 to P7 have reached **end of service life (EOSL)**, and
that Dell recommends upgrading to the latest target code or latest supported version.

## Other Notes from the Release Notes

- The Flash-based UI reached end of support on December 31, 2020; GeoSynchrony 6.2 introduced an HTML5 UI
- VPLEX Performance Monitor (VPM) is supported only up to GeoSynchrony 5.5.x
- Upgrading to 6.2.2 P1 needs KBA 000225190 afterwards, and VPLEX Witness must be redeployed from the SLES 15 OVA;
  see [Install and Upgrade](operations/install-upgrade.md)

## Key Terminology

**EOSS (end of service support)**
: The date after which Dell stops providing service support for that version.

**EOSL (end of service life)**
: The version is no longer serviced.

**Target code**
: The version Dell currently recommends; check Dell's support site.
