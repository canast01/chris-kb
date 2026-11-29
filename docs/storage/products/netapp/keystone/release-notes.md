---
tags:
  - netapp
description: "Version history and release notes for NetApp Keystone."
---
# NetApp Keystone — Release Notes

*Applies to: Keystone STaaS*

<div class="kb-summary">
Version history and release notes for NetApp Keystone.
</div>

![Release Notes](../../../../assets/keystone-release-notes.svg)

## Version History

The old table's version numbers, dates and features weren't verified, so they were
removed. NetApp lists Keystone STaaS changes **by date**. These are some of the 2026
dashboard changes:

| Date | Change | Source |
|---|---|---|
| 12 October 2026 | Health reports and ONTAP capacity views | [What's new](https://docs.netapp.com/us-en/keystone-staas/whats-new.html) |
| 20 July 2026 | Expiry and auto-renewal status | [What's new](https://docs.netapp.com/us-en/keystone-staas/whats-new.html) |
| 29 June 2026 | Better alerts for capacity and expiry | [What's new](https://docs.netapp.com/us-en/keystone-staas/whats-new.html) |

Before a change, also check the [fixed issues](https://docs.netapp.com/us-en/keystone-staas/release-notes/fixed-issues.html),
[known issues](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-issues.html) and
[known limitations](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-limitations.html). Since April 2024, NetApp has
only updated its **STaaS** guides. Its older
[Keystone subscription services](https://docs.netapp.com/us-en/keystone-staas/subscription-services-v1.html) guide is a PDF.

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

This depends on what you're changing:

- **Collector:** it updates automatically by default. See
  [Install & Upgrade](../operations/install-upgrade/)
- **Storage systems:** check who does this in your agreement, and follow NetApp's guide for
  that system
- **Subscription:** ask your KSM. Moving from version 1 to STaaS isn't a software upgrade
