---
tags:
  - security
description: "Version history and release notes for CyberArk."
---
# CyberArk — Release Notes

*Applies to: CyberArk (Idira) PAM Self-Hosted*

<div class="kb-summary">
Version history and release notes for CyberArk.
</div>

![Release Notes](../../../assets/cyberark-release-notes.svg)

## Before you begin

No special prerequisites — review the version table and cross-reference your deployed version before applying any update.

## Version History

CyberArk is now part of Palo Alto Networks, and the products are called [Idira](https://www.paloaltonetworks.com/idira). The dates are from the [vendor's list](https://docs.cyberark.com/end-of-life-policy/latest/en/content/eol-self-hosted-products.htm), read in December 2026. See also [which version you can upgrade to](operations/install-upgrade/index.md#can-i-go-there-directly).

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 15.2 | July 2026 | Long-term version | Support until July 2029. [Source](https://docs.cyberark.com/end-of-life-policy/latest/en/content/eol-self-hosted-products.htm) |
| 15.0 | December 2025 | | Support until December 2027. [Source](https://docs.cyberark.com/end-of-life-policy/latest/en/content/eol-self-hosted-products.htm) |
| 14.6 | June 2025 | Long-term version | Support until June 2028. [Source](https://docs.cyberark.com/end-of-life-policy/latest/en/content/eol-self-hosted-products.htm) |
| 14.4 | December 2024 | | Support until December 2026. [Source](https://docs.cyberark.com/end-of-life-policy/latest/en/content/eol-self-hosted-products.htm) |
| 14.2 | June 2024 | Long-term version | Support until June 2027. [Source](https://docs.cyberark.com/end-of-life-policy/latest/en/content/eol-self-hosted-products.htm) |
| 14.0 | January 2024 | Long-term version | Support until January 2027. [Source](https://docs.cyberark.com/end-of-life-policy/latest/en/content/eol-self-hosted-products.htm) |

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

Review the vendor's official upgrade documentation and compatibility matrix before beginning any version change. Validate that all dependent components (OS, drivers, integration plugins) support the target version. Perform upgrades in a staged approach: dev/test environment first, then production. Make a full backup right before the upgrade, and test it. Don't use a snapshot of the Vault instead. After the upgrade, run post-validation health checks and confirm all services are operating normally.
