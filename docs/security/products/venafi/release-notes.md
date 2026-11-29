---
tags:
  - security
description: "Version history and release notes for Venafi."
---
# Venafi — Release Notes

*Applies to: Venafi Trust Protection Platform*

<div class="kb-summary">
Version history and release notes for Venafi.
</div>

![Release Notes](../../../assets/venafi-release-notes.svg)

## Before you begin

No special prerequisites — review the version table and cross-reference your deployed version before applying any update.

## Version History

The old version list was removed because it hadn't been checked against the vendor's documentation. Venafi Trust Protection Platform is now called **Trust Protection Foundation**. These are the guides we used, and **there may be a newer version**. Check which versions are supported before you upgrade.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 26.1 | Not listed | Guides used to check the recovery steps | [Administration](https://docs.paloaltonetworks.com/trust-protection-foundation/Docs/26.1PDF/Administration_Guide.pdf), [Installation](https://docs.paloaltonetworks.com/trust-protection-foundation/Docs/26.1PDF/Installation_Guide.pdf) |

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
