---
tags:
  - confluence
description: "Version history and release notes for Confluence."
---
# Confluence — Release Notes

*Applies to: Confluence*

<div class="kb-summary">
Version history and release notes for Confluence.
</div>

![Release Notes](../../assets/confluence-release-notes.svg)

## Version History

Checked against Atlassian on 2026-11-29.

!!! warning "Confluence Data Center is ending"
    Sales to new customers ended on March 30, 2026. Data Center becomes read-only on
    **March 28, 2029**. See [Atlassian's timeline](https://www.atlassian.com/licensing/data-center-end-of-life).

| Version | Support ends | Summary | Notes |
|---------|--------------|---------|-------|
| 11.0 | 2028-10-08 | Latest version | [Support policy](https://confluence.atlassian.com/support/atlassian-support-end-of-life-policy-201851003.html) |
| 10.2 | 2027-12-02 | Long Term Support | [Support policy](https://confluence.atlassian.com/support/atlassian-support-end-of-life-policy-201851003.html) |
| 9.2 | **2026-12-10** | Long Term Support: plan upgrades now | [Support policy](https://confluence.atlassian.com/support/atlassian-support-end-of-life-policy-201851003.html) |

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
