---
tags:
  - aws
description: "Changes at AWS that need action: support plans, EKS versions, the end of Amazon Linux 2, and where to find news for your account."
---
# AWS: Release Notes

<div class="kb-summary">
AWS has no version of its own and changes every day. This page only lists changes that need action from you, and shows where to find the others.

*Applies to: AWS*
</div>

```d2
direction: right

n: "What's New\nall news"
h: "AWS Health\nonly your account"
l: "List of versions\nEKS, RDS, Lambda"
p: "Plan the change"

n -> p
h -> p: "most important"
l -> p
```

## Important changes

| Version | Released | Summary | Source |
|---------|----------|---------|--------|
| End of older support plans | 2027-01-01 | Developer, Business and Enterprise On-Ramp plans end. Business Support+, Enterprise and Unified Operations remain | [Support plans](https://aws.amazon.com/premiumsupport/plans/) |
| AWS CLI v2 2.42.4 | 2026-11-25 | Current AWS CLI v2 release (command reference pages used in this section are generated from it) | [CLI v2 changelog](https://raw.githubusercontent.com/aws/aws-cli/v2/CHANGELOG.rst), [tag commit](https://api.github.com/repos/aws/aws-cli/commits/2.42.4) |
| Amazon EKS Kubernetes 1.37 | 2026-10-01 | EKS release; standard support to 2027-12-01, extended support to 2028-12-01 | [EKS Kubernetes versions](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html) |
| Amazon EKS Kubernetes 1.36 | 2026-06-02 | EKS release; standard support to 2027-08-02 | [EKS Kubernetes versions](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html) |
| Amazon Linux 2 end of life | 2026-06-30 | AL2-based Lambda runtimes (Java 8/11/17 AL2, Python 3.11, provided.al2) only get critical patches until their deprecation dates | [Lambda runtimes](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html) |
| Amazon EKS Kubernetes 1.35 | 2026-01-27 | EKS release; standard support to 2027-03-27 | [EKS Kubernetes versions](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html) |
| IAM Identity Center rename | 2022-07-26 | AWS Single Sign-On renamed AWS IAM Identity Center; `sso`/`sso-admin` CLI namespaces unchanged | [What is IAM Identity Center?](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html) |

## Find out what affects you

1. **AWS Health** sends planned changes for resources in your account. Forward them to your team with [EventBridge](monitoring/eventbridge/index.md). See [AWS Health](monitoring/aws-health/index.md).
2. The mail addresses for operations and security in the account settings have to be right. AWS writes to them.
3. Compare your [list of versions](operations/install-upgrade/index.md#what-ends-soon) with the AWS calendars every three months.

## AWS CLI

```bash
aws --version
```

Version 2 gets new commands several times a week. If a command from the documentation doesn't exist, update the CLI first.

## See also

- [Upgrades](operations/install-upgrade/index.md)
- [Support cases](troubleshooting/escalation/index.md)
