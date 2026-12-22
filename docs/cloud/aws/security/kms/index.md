---
tags:
  - aws
  - security
description: "AWS KMS: which kind of key to use, key policies, sharing with other accounts, AccessDenied errors, rotation, and why deleting a key is dangerous."
---
# AWS KMS

<div class="kb-summary">
KMS stores the keys that encrypt your data. If a key is deleted, the data is lost forever, also in the backups. Disable a key instead, and wait to see whether something fails.

*Applies to: AWS KMS · AWS CLI v2*
</div>

```d2
direction: right

d: "Data on EBS, S3, RDS"
k: "Data key\nencrypts the data"
m: "KMS key\nencrypts the data key"
p: "Key policy\nwho may use it?"

p -> m
m -> k -> d
```

## Before you begin

- You know who manages the key and who uses it. These should be different people.
- For every key, there's an owner in a [tag](../../governance/tagging-standards/index.md).

## Which kind of key?

| Kind | Example | Use |
|---|---|---|
| AWS owned | Default of S3 (SSE-S3) | Nothing to do, no costs |
| AWS managed | `aws/ebs`, `aws/rds` | Simple. **Can't be shared** with other accounts |
| **Customer managed** | `alias/shop-prod` | If you need your own rights, a copy to another account, or proof |

A backup or AMI that's encrypted with an AWS managed key can't be used in another account. So choose your own key from the start for important systems.

## Create one

```bash
aws kms create-key --description "Shop production" --tags TagKey=owner,TagValue=team-shop --query KeyMetadata.Arn --output text
aws kms create-alias --alias-name alias/shop-prod --target-key-id <key-id>
aws kms enable-key-rotation --key-id <key-id> --rotation-period-in-days 365
```

After a rotation, the old versions stay inside. Old data can still be read, and nothing has to be encrypted again. If a key was stolen, rotation doesn't help. Then you need a **new key**, and have to encrypt the data again.

## Key policy

Rights in IAM alone aren't enough. The key policy has to allow the account first:

```json
{
  "Sid": "AllowIamPolicies",
  "Effect": "Allow",
  "Principal": { "AWS": "arn:aws:iam::<account-id>:root" },
  "Action": "kms:*",
  "Resource": "*"
}
```

!!! danger "Never remove this without another administrator in the policy"
    Otherwise nobody can manage the key any more. Only AWS Support can help then.

## Use from another account

1. Key policy: allow `kms:Decrypt`, `kms:GenerateDataKey*`, `kms:DescribeKey` for the other account.
2. In the other account: give the role the same rights in IAM, with the full ARN of the key.
3. For EBS and Auto Scaling, also `kms:CreateGrant`.

## AccessDenied

```bash
aws kms describe-key --key-id <key-id> --query 'KeyMetadata.[KeyManager,KeyState,DeletionDate]'
aws kms get-key-policy --key-id <key-id> --policy-name default --query Policy --output text | jq .
aws kms list-grants --key-id <key-id> --query 'Grants[].[GranteePrincipal,Operations]'
```

| What you see | Cause |
|---|---|
| S3 says `Access Denied`, but the bucket policy is right | `kms:Decrypt` is missing |
| A server stops right after the start (`Client.InternalError`) | The role or Auto Scaling may not use the key of the volume |
| `KMSInvalidStateException`, `DisabledException` | The key is disabled or waits for deletion |
| Works in one Region only | Keys belong to a Region |
| `ThrottlingException` | Too many requests. For S3, turn on *Bucket Keys* |

Look in CloudTrail for `Decrypt` with an error. It shows who asked for which key.

## A key isn't needed any more

1. Look in CloudTrail for the last use. Remember old backups, snapshots and archives.
2. **Disable** it: `aws kms disable-key --key-id <key-id>`. You can undo this at any time.
3. Wait some weeks, at best over the end of a month and a restore test.
4. Only then schedule the deletion, with the longest time of 30 days.
5. Set an [alarm](https://docs.aws.amazon.com/kms/latest/developerguide/deleting-keys-creating-cloudwatch-alarm.html) for the use of a key that waits for deletion.

Was it scheduled by mistake?

```bash
aws kms cancel-key-deletion --key-id <key-id>
aws kms enable-key --key-id <key-id>
```

A key costs about one dollar per month. That's never a reason to hurry.

## Sources

- [Delete a key](https://docs.aws.amazon.com/kms/latest/developerguide/deleting-keys.html)
- [Rotation](https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html)
- [Key policies](https://docs.aws.amazon.com/kms/latest/developerguide/key-policies.html)

## See also

- [Encryption](../encryption/index.md)
- [Cross-account access](../../identity/cross-account-access/index.md)
