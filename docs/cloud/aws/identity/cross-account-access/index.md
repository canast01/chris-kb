---
tags:
  - aws
description: "AWS cross-account access: a role with trust on both sides, external ID for partners, resource policies, profiles for the CLI, and error search."
---
# AWS Cross-Account Access

<div class="kb-summary">
To work in another account, you take on a role there. Both sides have to agree: the other account trusts you, and your own account lets you go.

*Applies to: AWS IAM · AWS STS · AWS CLI v2*
</div>

```d2
direction: right

a: "Account A" {
  u: "Role of the program"
  p: "May use\nsts:AssumeRole"
  u -> p
}
b: "Account B" {
  t: "Trust policy\ntrusts account A"
  r: "Role with rights\nin account B"
  t -> r
}

a.p -> b.t: "AssumeRole"
```

## For your own people

Use **IAM Identity Center**. It creates the roles in all accounts and shows them on one page. The rest of this page is for programs and partners.

## Set it up

**Account B**: a role with this trust policy.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::<account-a>:role/deploy" },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

`arn:aws:iam::<account-a>:root` doesn't mean the root user, but the **whole account A**. Then the administrators there decide who may use the role.

**Account A**: the role `deploy` needs this right.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Effect": "Allow", "Action": "sts:AssumeRole", "Resource": "arn:aws:iam::<account-b>:role/deploy-target" }
  ]
}
```

## Use it

In `~/.aws/config`, and the CLI changes the role by itself:

```ini
[profile target]
role_arn = arn:aws:iam::<account-b>:role/deploy-target
source_profile = default
```

```bash
aws sts get-caller-identity --profile target      # has to show account B
```

## For another company

Give a partner a role, never an access key. Ask for their account number, and add an **external ID** that the partner creates for each customer:

```json
"Condition": { "StringEquals": { "sts:ExternalId": "<id-from-the-partner>" } }
```

Without it, another customer of the same partner could enter your role number there and reach your account. It isn't a password, but it prevents this mix-up.

Write down who the partner is, what they may do, and until when. Check it every year.

## Without a role: resource policies

S3 buckets, KMS keys, SQS queues, SNS topics, Lambda functions and secrets can allow another account directly. Then the program keeps its own rights at the same time, which helps when copying between two accounts.

Limit the access to your organization:

```json
"Condition": { "StringEquals": { "aws:PrincipalOrgID": "<organization-id>" } }
```

For subnets, Transit Gateways and similar things, use AWS Resource Access Manager.

## Doesn't work

1. `aws sts get-caller-identity`: is it really the role that you expect?
2. Trust policy in B: is the account number right? Does a condition (MFA, external ID, organization) stop you?
3. Policy in A: is `sts:AssumeRole` allowed for **this** role?
4. SCPs of both accounts.
5. The role works, but not the data: KMS keys need the right in the **key policy** too. AWS managed keys (`aws/s3`, `aws/ebs`) can't be used from another account.
6. S3 files written by another account may belong to that account. Set *Object Ownership* to **Bucket owner enforced**.

In CloudTrail of account B, look for `AssumeRole`. If there's no event, look in account A.

## Sources

- [Access with roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/tutorial_cross-account-with-roles.html)
- [External ID](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_common-scenarios_third-party.html)
- [Decision for two accounts](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html)

## See also

- [IAM roles](../iam-roles/index.md)
- [Account structure](../../governance/account-structure/index.md)
