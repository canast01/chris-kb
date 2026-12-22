---
tags:
  - aws
  - security
description: "How AWS decides whether an action is allowed, permissions boundaries that can't be avoided, finding administrators, and closing public access."
---
# AWS Access Control

<div class="kb-summary">
Several kinds of policies work together. An explicit "Deny" anywhere always wins, and without an "Allow", everything is forbidden.

*Applies to: AWS IAM · AWS Organizations · Amazon S3 · AWS CLI v2*
</div>

```d2
direction: down

a: "Request"
d: "Deny in any policy?" {shape: diamond}
o: "Do SCP and RCP allow it?" {shape: diamond}
b: "Does the boundary allow it?" {shape: diamond}
i: "Does IAM or the resource allow it?" {shape: diamond}
y: "Allowed"
n: "Access Denied"

a -> d
d -> o: "no"
o -> b: "yes"
b -> i: "yes, or none"
i -> y: "yes"
d -> n: "yes"
o -> n: "no"
b -> n: "no"
i -> n: "no"
```

The picture is simplified. For access from another account, **both** sides have to allow it.

## Before you begin

- Save the old version of each policy before you change it.
- Test in an account that isn't important.

## Which kind for what?

| Kind | Who manages it | Use |
|---|---|---|
| [SCP](../../governance/service-control-policies/index.md) | Central team | What nobody in an account may do |
| Resource control policy (RCP) | Central team | Who may reach data from outside, for example S3 |
| Permissions boundary | Platform team | Teams create roles themselves, but not too powerful ones |
| [IAM policy](../../identity/iam-policies/index.md) | Team | What a role may do |
| Resource policy | Owner of the data | Who may use this bucket, key or queue |

## Boundary: let teams create roles

A boundary is the upper limit for a role. It doesn't give any rights by itself. The important part is that the team can **only** create roles **with** this boundary, and can't remove it:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "RolesOnlyWithBoundary",
      "Effect": "Allow",
      "Action": ["iam:CreateRole", "iam:PutRolePolicy", "iam:AttachRolePolicy", "iam:PutRolePermissionsBoundary"],
      "Resource": "arn:aws:iam::<account-id>:role/team-shop/*",
      "Condition": {
        "StringEquals": { "iam:PermissionsBoundary": "arn:aws:iam::<account-id>:policy/team-boundary" }
      }
    },
    {
      "Sid": "KeepTheBoundary",
      "Effect": "Deny",
      "Action": ["iam:DeleteRolePermissionsBoundary", "iam:CreatePolicyVersion", "iam:DeletePolicy", "iam:SetDefaultPolicyVersion"],
      "Resource": ["arn:aws:iam::<account-id>:policy/team-boundary", "arn:aws:iam::<account-id>:role/*"]
    }
  ]
}
```

Without the second part, the team could simply change the boundary.

## Who's an administrator?

```bash
aws iam list-entities-for-policy --policy-arn arn:aws:iam::aws:policy/AdministratorAccess \
  --query '[PolicyUsers[].UserName,PolicyRoles[].RoleName,PolicyGroups[].GroupName]'
```

Hidden administrators are roles with `iam:PassRole` for all roles, `iam:*`, or the right to change policies. IAM Access Analyzer and the [permission review](../../identity/permission-review/index.md) help to find them.

## No public access

```bash
# For the whole account
aws s3control get-public-access-block --account-id <account-id>
aws s3control put-public-access-block --account-id <account-id> \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true

# Snapshots and images that are public
aws ec2 describe-snapshots --owner-ids self --restorable-by-user-ids all --query 'Snapshots[].SnapshotId'
aws ec2 describe-images --owners self --filters Name=is-public,Values=true --query 'Images[].ImageId'
```

First check whether a bucket is public on purpose, for example for a website. Better use CloudFront for that.

`put-bucket-policy` **replaces** the whole policy of a bucket. Save the old one before: `aws s3api get-bucket-policy --bucket <bucket> --query Policy --output text > old.json`

## Test

```bash
aws iam simulate-principal-policy --policy-source-arn <role-arn> \
  --action-names s3:PutObject s3:DeleteObject --resource-arns 'arn:aws:s3:::<bucket>/*' \
  --query 'EvaluationResults[].[EvalActionName,EvalDecision]' --output table
```

If something is refused, go on with [Access Denied](../../identity/iam-policies/index.md#access-denied).

## Sources

- [How AWS decides](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)
- [Permissions boundaries](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html)
- [Resource control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_rcps.html)

## See also

- [Authentication](../authentication/index.md)
- [Cross-account access](../../identity/cross-account-access/index.md)
