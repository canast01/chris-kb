---
tags:
  - security
description: "Version history and release notes for Certificates."
---
# Certificates — Release Notes

*Applies to: All products (Security)*

<div class="kb-summary">
Version history and release notes for Certificates.
</div>

![Release Notes](../../assets/certificates-release-notes.svg)

## Before you begin

No special prerequisites — review the version table and cross-reference your deployed version before applying any update.

## Version History

Certificate management doesn't have its own versions, so the old list was removed. These limits apply to **publicly trusted** TLS certificates. Your internal CA sets its own.

| Version | Starts | Summary | Notes |
|---------|--------|---------|-------|
| 200 days | 2026-03-15 | Longest validity for new certificates | [Baseline Requirements](https://cabforum.org/working-groups/server/baseline-requirements/requirements/) |
| 100 days | 2027-03-15 | Longest validity for new certificates | [Baseline Requirements](https://cabforum.org/working-groups/server/baseline-requirements/requirements/) |
| 47 days | 2029-03-15 | Longest validity for new certificates | [Baseline Requirements](https://cabforum.org/working-groups/server/baseline-requirements/requirements/) |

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
