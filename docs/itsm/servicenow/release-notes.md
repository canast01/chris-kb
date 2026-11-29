---
tags:
  - servicenow
description: "Version history and release notes for ServiceNow."
---
# ServiceNow — Release Notes

*Applies to: ServiceNow*

<div class="kb-summary">
Version history and release notes for ServiceNow.
</div>

![Release Notes](../../assets/servicenow-release-notes.svg)

## Version History

Checked against ServiceNow's documentation on 2026-11-29. Releases with unverified dates were removed. Many pages in this section were written for Washington DC or Xanadu, so check the steps against your release. **Check which releases are still supported** before you plan an upgrade.

| Version | Docs updated | Summary | Notes |
|---------|--------------|---------|-------|
| Brazil | 2026-11-06 | General release, according to the documentation changelog | [Changelog](https://github.com/ServiceNow/ServiceNowDocs/blob/brazil/README.md) |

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
