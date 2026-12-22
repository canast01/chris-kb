---
tags:
  - aws
  - security
description: "Harden an AWS account step by step: what to check, how to check it, and how to turn it on without breaking anything."
---
# AWS Hardening

<div class="kb-summary">
A list for a new or an old account. Check first, and then change one thing after the other. Some steps can stop systems that still use an old way.

*Applies to: AWS · AWS CLI v2*
</div>

```d2
direction: right

a: "Account\nroot, MFA, no old keys"
l: "Logs\nCloudTrail, Config, flow logs"
n: "Network\nno open ports, no default VPC"
d: "Data\nencrypted, not public"
w: "Watch\nGuardDuty, Security Hub"

a -> l -> n -> d -> w
```

## Before you begin

- Write down the current state, so you can go back.
- Start with a test account.
- In an organization, set these things centrally, and not in each account.

## Check

```bash
# Root: MFA on, no access keys. Good is 1 and 0
aws iam get-account-summary --query 'SummaryMap.[AccountMFAEnabled,AccountAccessKeysPresent]'

# Trail for all Regions, with protected files
aws cloudtrail describe-trails --query 'trailList[].[Name,IsMultiRegionTrail,LogFileValidationEnabled,IsOrganizationTrail]' --output table

# Public access to S3 for the whole account
aws s3control get-public-access-block --account-id <account-id>

# For each Region
aws ec2 get-ebs-encryption-by-default --query EbsEncryptionByDefault
aws ec2 get-snapshot-block-public-access-state --query State
aws ec2 get-instance-metadata-defaults
aws guardduty list-detectors --query DetectorIds
aws configservice describe-configuration-recorder-status --query 'ConfigurationRecordersStatus[].[name,recording,lastStatus]'
```

If an account belongs to an organization with *centralized root access*, the first number can be 0. That's fine if the root user has no password.

## Turn on

| What | How | Can it break something? |
|---|---|---|
| MFA for root and all people | [Authentication](../authentication/index.md) | No |
| Remove old access keys | [Access keys](../../identity/access-keys/index.md) | **Yes**, deactivate first |
| CloudTrail | [Set up a trail](../../monitoring/cloudtrail/index.md#set-up-a-trail) | No |
| AWS Config | [AWS Config](../../governance/aws-config/index.md) | No, but watch the costs |
| Block public access for S3 | [Access control](../access-control/index.md#no-public-access) | **Yes**, public websites |
| Block public snapshots | `aws ec2 enable-snapshot-block-public-access --state block-all-sharing` | Rarely |
| Encryption for EBS | [Encryption](../encryption/index.md#default-settings) | Rarely |
| Only IMDSv2 | [Authentication](../authentication/index.md#servers-on-ec2) | **Yes**, old programs |
| Close open ports | [Security groups](../../networking/security-groups/index.md#open-to-the-whole-internet) | **Yes**, check with flow logs |
| GuardDuty | [GuardDuty](../guardduty/index.md#turn-it-on) | No |
| Security Hub | [Security Hub](../security-hub/index.md#turn-it-on) | No |
| Only approved Regions | [SCP](../../governance/service-control-policies/index.md#example-protect-the-log-and-stay-in-the-region) | **Yes**, worldwide services need an exception |

## Default VPC

Each Region has one, and servers there get a public address. Is it empty?

```bash
V=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text); echo "$V"
aws ec2 describe-network-interfaces --filters Name=vpc-id,Values="$V" --query 'NetworkInterfaces[].[NetworkInterfaceId,Description]' --output table
```

Only if the second list is empty, delete the VPC in the console. It removes the subnets and the gateway with it. If you need it again, use `aws ec2 create-default-vpc`.

## Servers

- Start from a [hardened image](../../compute/amis/index.md), for example with the CIS Benchmark.
- [Patch](../../compute/patch-manager/index.md) every month, and check with [Inspector](../inspector/index.md).
- Log in with [Session Manager](../../compute/systems-manager/index.md#log-in), not SSH.

## Keep it that way

Security Hub shows each day what has changed. Look at the result once a week, and put the most important rules into an SCP.

## Sources

- [Security best practices controls](https://docs.aws.amazon.com/securityhub/latest/userguide/fsbp-standard.html)
- [CIS AWS Benchmark](https://docs.aws.amazon.com/securityhub/latest/userguide/cis-aws-foundations-benchmark.html)

## See also

- [AWS security](../index.md)
- [Compliance review](../../governance/compliance-review/index.md)
