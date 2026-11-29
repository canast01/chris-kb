---
tags:
  - windows
description: "Version history and release notes for Active Directory."
---
# Active Directory — Release Notes

*Applies to: Windows Server 2022 · Active Directory*

<div class="kb-summary">
Version history and release notes for Active Directory.
</div>

![Release Notes](../../../assets/active-directory-release-notes.svg)

## Version History

Checked against Microsoft on 2026-11-29. Sources: [Functional levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels), [schema](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/find-active-directory-schema) and [Windows Server releases](https://learn.microsoft.com/en-us/windows-server/get-started/windows-server-release-info).

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| Windows Server 2025 | 2024-11-01 | Schema 91. New 2025 functional level, with optional 32k database pages | Every DC must run Server 2025 for the 2025 level. [Functional levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels), [Schema](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/find-active-directory-schema), [Releases](https://learn.microsoft.com/en-us/windows-server/get-started/windows-server-release-info) |
| Windows Server 2022 | 2021-08-18 | Schema 88. Uses the 2016 functional level | No new functional level. [Functional levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels), [Schema](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/find-active-directory-schema), [Releases](https://learn.microsoft.com/en-us/windows-server/get-started/windows-server-release-info) |
| Windows Server 2019 | 2018-11-13 | Schema 88. Uses the 2016 functional level | No new functional level. [Functional levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels), [Schema](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/find-active-directory-schema), [Releases](https://learn.microsoft.com/en-us/windows-server/get-started/windows-server-release-info) |
| Windows Server 2016 | 2016-08-02 | Schema 87. 2016 functional level | Extended support ends 2027-01-12. [Functional levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels), [Schema](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/find-active-directory-schema), [Releases](https://learn.microsoft.com/en-us/windows-server/get-started/windows-server-release-info) |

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
