---
tags:
  - aws
description: "Version history and release notes for Amazon EVS."
---
# AWS EVS — Release Notes

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*

<div class="kb-summary">
Version history and release notes for Amazon EVS.
</div>

![Release Notes](../../../assets/evs-release-notes.svg)

## Version History

Amazon EVS has no product version numbers of its own; it is versioned by the VCF releases and instance types it supports. The milestones below were checked on 2026-11-26 against the AWS What's New posts and the EVS User Guide document history.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| EDO + r7i, VCF 9.1.1 | 2026-11-17 | r7i.metal-24xl/-48xl (diskless) for VCF 9.x, external principal storage (Amazon FSx for NetApp ONTAP), EVS Deployment Orchestrator (EDO), EVS Agent Skill | [AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-evs-r7i-agent-skill-support/); EDO VCF 9.1.1 support logged 2026-11-16 in the [document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| i7i.metal-48xl | 2026-08-27 | i7i.metal-48xl instance type added | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| VCF 9.0 / 9.1 | 2026-07-06 | VCF 9.0 and 9.1 supported in all EVS Regions (Self-deployed mode, `SELF_DEPLOYED`); Solutions for EVS GitHub repository | [AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/07/amazon-evs-vcf9/) |
| 32 hosts per environment | 2026-05-18 | Up to 32 hosts in each EVS environment | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| Self-deployed mode | 2026-05-06 | Self-deployed mode (you install VCF; VCF 9.0 and 9.1) documented | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| i7i.metal-24xl | 2026-04-27 | i7i.metal-24xl instance type added | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| VCF 5.2.2 | 2026-01-20 | VCF 5.2.2 supported; VCF and ESX version selection at environment and host creation | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |
| GA (VCF 5.2.1) | 2025-08-05 | General availability: VCF 5.2.1 on i4i.metal in six Regions, license portability (bring your own VCF subscription), on-demand, 1-year and 3-year options | [AWS What's New](https://aws.amazon.com/about-aws/whats-new/2025/08/aws-general-availability-amazon-elastic-evs/) |
| User Guide release | 2025-06-09 | Initial EVS User Guide release (before GA) | [Document history](https://docs.aws.amazon.com/evs/latest/userguide/doc-history.html) |

!!! note "VCF 9.x and r7i.metal are now supported"
    The rest of this section was originally written for EVS-deployed VCF 5.2.1 on i4i.metal. Since 2026-07-06 EVS also supports VCF 9.0/9.1 in Self-deployed mode, and since 2026-11-17 the diskless r7i.metal-24xl/-48xl types with external principal storage for VCF 9.x. See [Supported VCF versions and instance types](https://docs.aws.amazon.com/evs/latest/userguide/versions-provided.html).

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
