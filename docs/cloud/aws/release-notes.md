---
tags:
  - aws
description: "Version history and release notes for AWS."
---
# AWS — Release Notes

*Applies to: AWS*

<div class="kb-summary">
Version history and release notes for AWS.
</div>

![Release Notes](../../assets/aws-release-notes.svg)

## Version History

AWS is a continuously released cloud platform with no single product version. The rows below are dated, verified changes that affect the commands and runtimes used in this section.

| Version | Released | Summary | Source |
|---------|----------|---------|--------|
| AWS CLI v2 2.42.4 | 2026-11-25 | Current AWS CLI v2 release (command reference pages used in this section are generated from it) | [CLI v2 changelog](https://raw.githubusercontent.com/aws/aws-cli/v2/CHANGELOG.rst), [tag commit](https://api.github.com/repos/aws/aws-cli/commits/2.42.4) |
| Amazon EKS Kubernetes 1.37 | 2026-10-01 | EKS release; standard support to 2027-12-01, extended support to 2028-12-01 | [EKS Kubernetes versions](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html) |
| Amazon EKS Kubernetes 1.36 | 2026-06-02 | EKS release; standard support to 2027-08-02 | [EKS Kubernetes versions](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html) |
| Amazon Linux 2 end of life | 2026-06-30 | AL2-based Lambda runtimes (Java 8/11/17 AL2, Python 3.11, provided.al2) only get critical patches until their deprecation dates | [Lambda runtimes](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html) |
| Amazon EKS Kubernetes 1.35 | 2026-01-27 | EKS release; standard support to 2027-03-27 | [EKS Kubernetes versions](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html) |
| IAM Identity Center rename | 2022-07-26 | AWS Single Sign-On renamed AWS IAM Identity Center; `sso`/`sso-admin` CLI namespaces unchanged | [What is IAM Identity Center?](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html) |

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
