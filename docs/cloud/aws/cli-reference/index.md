---
tags:
  - aws
description: "AWS CLI: install and sign in, choose the right account and Region, filter output with query, errors, and pages for each service."
---
# AWS CLI Reference

<div class="kb-summary">
Before each change, check two things: which account, and which Region. Most "not found" errors and many accidents come from the wrong one.

*Applies to: AWS CLI v2*
</div>

```d2
direction: right

w: "Who am I?\nwhich account, which Region"
l: "Look first\ndescribe, list"
d: "Test\n--dry-run"
c: "Change one thing"
v: "Look again"

w -> l -> d -> c -> v
```

## Start

```bash
aws --version                                  # should start with aws-cli/2
aws configure sso                              # once
aws sso login --profile prod
export AWS_PROFILE=prod AWS_REGION=eu-west-1

aws sts get-caller-identity                    # account and role
aws configure list                             # where do the settings come from?
```

Access keys in the variables `AWS_ACCESS_KEY_ID` and others win over the profile. If you're in the wrong account, look there first.

## Show only what you need

`--query` picks fields out of the answer. `--filters` lets AWS search, which is faster with many resources:

```bash
aws ec2 describe-instances \
  --filters Name=tag:environment,Values=prod Name=instance-state-name,Values=running \
  --query 'Reservations[].Instances[].[InstanceId,InstanceType,PrivateIpAddress]' --output table
```

| Option | Use |
|---|---|
| `--output table` | For people |
| `--output text` | For scripts and loops |
| `--output json` with `jq` | For everything complex |
| `--no-cli-pager` | Without the pager. Permanently: `export AWS_PAGER=""` |
| `--max-items 20` | Only the first ones |
| `--debug` | Shows each request. Can contain secrets |

## Test before a change

Many EC2 commands know `--dry-run`. `DryRunOperation` means that it would have worked. `UnauthorizedOperation` means that you lack the right.

For CloudFormation, use a change set, and for S3 `--dryrun` (without the second hyphen).

## Wait until it's done

```bash
aws ec2 wait instance-running --instance-ids <instance-id>
```

## Errors

| Message | Cause |
|---|---|
| `Unable to locate credentials` | Not signed in, or the wrong profile |
| `ExpiredToken`, `Token has expired` | `aws sso login` again |
| `AccessDenied`, `UnauthorizedOperation` | See [IAM policies](../identity/iam-policies/index.md#access-denied) |
| `InvalidInstanceID.NotFound` and similar | Usually the wrong Region |
| `Could not connect to the endpoint URL` | Typing mistake in the Region, or the network |
| `SignatureDoesNotMatch`, `RequestTimeTooSkewed` | The clock of the computer is wrong |
| `Throttling`, `RequestLimitExceeded` | Too many calls. Set `AWS_RETRY_MODE=adaptive`, and make pauses |

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="ec2-instances/"><strong>EC2 instances</strong><span>Find, start, stop and resize servers.</span></a>
<a class="kb-card" href="ec2-storage/"><strong>EC2 storage</strong><span>Volumes, snapshots and images.</span></a>
<a class="kb-card" href="s3/"><strong>S3</strong><span>Copy, check and search files.</span></a>
<a class="kb-card" href="iam/"><strong>IAM</strong><span>Users, roles and rights.</span></a>
<a class="kb-card" href="vpc/"><strong>VPC</strong><span>Networks, routes and firewalls.</span></a>
<a class="kb-card" href="cloudwatch/"><strong>CloudWatch</strong><span>Metrics, alarms and logs.</span></a>
<a class="kb-card" href="cloudformation/"><strong>CloudFormation</strong><span>Stacks, change sets and errors.</span></a>
<a class="kb-card" href="rds/"><strong>RDS</strong><span>Databases and snapshots.</span></a>
<a class="kb-card" href="eks/"><strong>EKS</strong><span>Clusters and node groups.</span></a>
<a class="kb-card" href="ssm/"><strong>Systems Manager</strong><span>Sessions, commands and parameters.</span></a>
<a class="kb-card" href="lambda/"><strong>Lambda</strong><span>Functions, tests and logs.</span></a>
</div>

## Sources

- [AWS CLI user guide](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-welcome.html)
- [Filter output](https://docs.aws.amazon.com/cli/latest/userguide/cli-usage-filter.html)
- [Errors](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-troubleshooting.html)
