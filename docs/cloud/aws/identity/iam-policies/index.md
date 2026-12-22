---
tags:
  - aws
description: "AWS IAM policies: read a policy, write one with few rights, common mistakes with Resource and Condition, test before use, and find the reason for Access Denied."
---
# AWS IAM Policies

<div class="kb-summary">
A policy is a list of rules: allow or deny, which action, on which resource, and under which condition. Start with little, test it, and add what's missing.

*Applies to: AWS IAM · AWS CLI v2*
</div>

```d2
direction: right

s: "Statement"
e: "Effect\nAllow or Deny"
a: "Action\ns3:GetObject"
r: "Resource\narn:aws:s3:::reports/*"
c: "Condition\nonly with MFA,\nonly from this VPC"

s -> e
s -> a
s -> r
s -> c
```

## Example

Read and write files in one folder, and nothing else:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ListFolder",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::reports",
      "Condition": { "StringLike": { "s3:prefix": "sales/*" } }
    },
    {
      "Sid": "UseFiles",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::reports/sales/*"
    }
  ]
}
```

`Version` is always `2012-10-17`. It's the version of the language, not a date that you should change.

## Kinds of policies

| Kind | Attached to | Gives rights? |
|---|---|---|
| Identity policy | User, group, role | Yes |
| Resource policy | S3 bucket, KMS key, SQS queue … | Yes, also to other accounts |
| Permissions boundary | User, role | No, it only limits |
| SCP and RCP | Account, OU | No, they only limit |
| Session policy | One session | No, it only limits |

## Common mistakes

| Mistake | Correct |
|---|---|
| `s3:ListBucket` on `bucket/*` | List rights belong to the bucket: `arn:aws:s3:::bucket`. File rights belong to `bucket/*` |
| A resource for an action that has none | Many `Describe` and `List` actions need `"Resource": "*"` |
| Two values under one key in `Condition` | They mean OR. Different keys mean AND |
| `NotAction` with `Allow` | Allows everything else, also new services. Normally only useful with `Deny` |
| `Deny` with `StringNotEquals` | Also applies if the key is **missing** in the request. Add `…IfExists`, or test for `Null` |
| Policy for a KMS key without the account | Nobody can manage the key any more |

Which resources and conditions an action supports is in the [Service Authorization Reference](https://docs.aws.amazon.com/service-authorization/latest/reference/reference.html).

## Test

```bash
# Errors and warnings in the text
aws accessanalyzer validate-policy --policy-type IDENTITY_POLICY --policy-document file://policy.json \
  --query 'findings[].[findingType,issueCode,findingDetails]' --output table

# Would this be allowed?
aws iam simulate-principal-policy --policy-source-arn <role-arn> \
  --action-names s3:GetObject --resource-arns arn:aws:s3:::reports/sales/jan.csv \
  --query 'EvaluationResults[].[EvalActionName,EvalDecision]' --output table
```

The simulator doesn't know everything, for example resource policies of other accounts. A real test with the role is the best proof.

**Access Analyzer** can also write a policy from CloudTrail, with the actions that a role has really used. Check it, because rare tasks are missing.

## Access Denied

1. Who am I? `aws sts get-caller-identity`
2. Read the message to the end. It often names the kind of policy:

    | Message | Look at |
    |---|---|
    | `because no identity-based policy allows …` | Policy of the role |
    | `with an explicit deny in a service control policy` | [SCP](../../governance/service-control-policies/index.md) |
    | `with an explicit deny in a resource-based policy` | Bucket policy, key policy |
    | `because no permissions boundary allows …` | Boundary |

3. Is there an encoded message? `aws sts decode-authorization-message --encoded-message <text> --query DecodedMessage --output text | jq .`
4. Look for the event in [CloudTrail](../../monitoring/cloudtrail/index.md), with `errorCode` = `AccessDenied`.

## Limits

A managed policy can have 6,144 characters (spaces don't count), and five versions. At first, 10 managed policies can be attached to a role. If the space isn't enough, combine actions with `*`, such as `ec2:Describe*`.

## Sources

- [Policy elements](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements.html)
- [Access Denied messages](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)
- [IAM quotas](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_iam-quotas.html)

## See also

- [IAM](../iam/index.md)
- [Permission review](../permission-review/index.md)
