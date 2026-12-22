---
tags:
  - aws
  - security
description: "Sign in to AWS safely: people with Identity Center and MFA, servers with roles, pods in EKS, and an emergency account that is tested."
---
# AWS Authentication

<div class="kb-summary">
People sign in with Identity Center and MFA. Servers and programs use roles. After that, nobody needs a permanent access key.

*Applies to: AWS IAM · IAM Identity Center · Amazon EKS · AWS CLI v2*
</div>

```d2
direction: right

p: "People"
i: "Identity Center\nwith MFA"
s: "EC2, Lambda"
k: "Pod in EKS"
g: "GitHub Actions"
r: "Role\nkeys for a short time"
a: "AWS services"

p -> i -> r
s -> r
k -> r: "Pod Identity"
g -> r: "OIDC"
r -> a
```

## Before you begin

- Test each change with a second administrator who's still signed in.
- Never change the only working administrator account.

## People

1. Connect Identity Center to your directory, and require MFA. Passkeys and security keys are the best kind, because they can't be used on a fake page.
2. Give rights to **groups**, not to persons.
3. Choose a short session for administrators, for example 1 to 4 hours.

```bash
aws configure sso
aws sso login --profile prod
aws sts get-caller-identity --profile prod
```

Who still has an IAM user, and is MFA missing?

```bash
aws iam generate-credential-report
aws iam get-credential-report --query Content --output text | base64 -d | cut -d, -f1,4,5,8,9,14
```

The columns are user, password on, last use of the password, MFA on, key 1 active, and key 2 active. If you get `ReportInProgress`, wait some seconds.

## Root user

Each account has one. Use it only for the few tasks that need it. In an organization, you can remove its password and keys in the member accounts with *centralized root access*. See [IAM](../../identity/iam/index.md#a-new-account).

## Servers on EC2

A server gets a role through its instance profile. Allow only **IMDSv2**, so an attacker can't steal the keys through a mistake in a web application:

```bash
# Who still allows the old version?
aws ec2 describe-instances --filters Name=metadata-options.http-tokens,Values=optional \
  --query 'Reservations[].Instances[].[InstanceId,Tags[?Key==`Name`]|[0].Value]' --output table

# Is it really used? 0 means no
aws cloudwatch get-metric-statistics --namespace AWS/EC2 --metric-name MetadataNoToken \
  --dimensions Name=InstanceId,Value=<instance-id> --start-time <two-weeks-ago> --end-time <now> --period 86400 --statistics Sum

# Change one server, and set the default for new ones in this Region
aws ec2 modify-instance-metadata-options --instance-id <instance-id> --http-tokens required
aws ec2 modify-instance-metadata-defaults --http-tokens required --http-put-response-hop-limit 2
```

If containers on the server need the keys, the hop limit has to be 2.

## Pods in EKS

For new clusters, use **EKS Pod Identity**. It's simpler than the older way with OIDC (IRSA):

```bash
aws eks create-addon --cluster-name <cluster> --addon-name eks-pod-identity-agent
aws eks create-pod-identity-association --cluster-name <cluster> --namespace shop --service-account shop-api --role-arn <role-arn>
```

The trust policy of the role allows `pods.eks.amazonaws.com` the actions `sts:AssumeRole` and `sts:TagSession`. Restart the pods after that.

## GitHub Actions and other programs

See [IAM roles](../../identity/iam-roles/index.md#role-for-github-actions). If there's really no way without a key, read [Access keys](../../identity/access-keys/index.md) first.

## Emergency access

If your directory or Identity Center fails, you need another way:

- Two IAM users for emergencies in one account, each with a hardware key as MFA
- The rights come through a group, and roles in the other accounts trust this account
- Passwords and keys are in two safes
- Each sign-in sends an alarm
- Test it every three months, and write down the result

## Sources

- [Best practices for IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [Emergency access](https://docs.aws.amazon.com/singlesignon/latest/userguide/emergency-access.html)
- [IMDSv2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html)
- [EKS Pod Identity](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html)

## See also

- [Access control](../access-control/index.md)
- [IAM](../../identity/iam/index.md)
