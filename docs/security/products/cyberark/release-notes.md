---
tags:
  - security
description: "Version history and release notes for CyberArk."
---
# CyberArk — Release Notes

*Applies to: CyberArk PAS 12.x*

<div class="kb-summary">
Version history and release notes for CyberArk.
</div>

![Release Notes](../../../assets/cyberark-release-notes.svg)

## Before you begin

No special prerequisites — review the version table and cross-reference your deployed version before applying any update.

## Version History

The old version list was removed because we couldn't check it against official release notes. Use the official guide for **your exact version and setup**, or contact [vendor support](https://support.paloaltonetworks.com/). CyberArk is now part of Palo Alto Networks, and the products are called [Idira](https://www.paloaltonetworks.com/idira). Check which versions are supported, and the upgrade path, before you plan an upgrade.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| See the vendor | Not listed | CyberArk products are now called Idira | [Idira](https://www.paloaltonetworks.com/idira) |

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
