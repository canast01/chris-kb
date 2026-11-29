---
tags:
  - linux
description: "Version history and release notes for Linux."
---
# Linux — Release Notes

*Applies to: Linux (RHEL / Ubuntu / Debian)*

<div class="kb-summary">
Version history and release notes for Linux.
</div>

![Release Notes](../../assets/linux-release-notes.svg)

## Version History

Checked against Red Hat and Ubuntu on 2026-11-29.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| RHEL 10.3 | 2026-11-10 | Kernel 6.12.0-264.9.1.el10_3 | [Red Hat](https://access.redhat.com/articles/3078) |
| RHEL 9.9 | 2026-11-10 | Kernel 5.14.0-741.14.1.el9_9 | [Red Hat](https://access.redhat.com/articles/3078) |
| RHEL 8.10 | 2024-05-22 | Kernel 4.18.0-553.el8_10 | [Red Hat](https://access.redhat.com/articles/3078) |
| Ubuntu 26.04 LTS | 2026-04 | Standard security maintenance until May 2031 | [Ubuntu](https://ubuntu.com/about/release-cycle) |
| Ubuntu 24.04 LTS | 2024-04 | Standard security maintenance until May 2029 | [Ubuntu](https://ubuntu.com/about/release-cycle) |
| Ubuntu 22.04 LTS | 2022-04 | Standard security maintenance until May 2027 | [Ubuntu](https://ubuntu.com/about/release-cycle) |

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
