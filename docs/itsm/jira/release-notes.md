---
tags:
  - jira
description: "Version history and release notes for Jira."
---
# Jira — Release Notes

*Applies to: Jira*

<div class="kb-summary">
Version history and release notes for Jira.
</div>

![Release Notes](../../assets/jira-release-notes.svg)

## Version History

Checked against Atlassian on 2026-11-29.

!!! warning "Jira Data Center is ending"
    Sales to new customers ended on March 30, 2026. Data Center becomes read-only on
    **March 28, 2029**. See [Atlassian's timeline](https://www.atlassian.com/licensing/data-center-end-of-life).

| Version | Support ends | Summary | Notes |
|---------|--------------|---------|-------|
| 11.3 | 2027-12-03 | Long Term Support. Needs Java 21 | [Support policy](https://confluence.atlassian.com/support/atlassian-support-end-of-life-policy-201851003.html) |
| 10.3 | **2026-12-05** | Long Term Support: upgrade now | [Support policy](https://confluence.atlassian.com/support/atlassian-support-end-of-life-policy-201851003.html) |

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
