---
tags:
  - aws
  - security
description: "AWS Secrets Manager: store passwords safely, let programs read them, automatic change of database passwords, failed rotation, and recovery."
---
# AWS Secrets Manager

<div class="kb-summary">
Secrets Manager stores passwords and keys, so they aren't in code or configuration files. It can also change them by itself. Programs have to load the password again after a change, otherwise they fail.

*Applies to: AWS Secrets Manager · AWS CLI v2*
</div>

```d2
direction: right

a: "Program\nwith a role"
s: "Secrets Manager" {
  c: "AWSCURRENT\ntoday's password"
  p: "AWSPREVIOUS\nthe last one"
}
d: "Database"
r: "Rotation\nfor example every 30 days"

a -> s: "read"
a -> d: "log in"
r -> s: "new password"
r -> d: "new password"
```

## Before you begin

- The program has a [role](../../identity/iam-roles/index.md) that may read exactly this secret (`secretsmanager:GetSecretValue`).
- With your own KMS key, the role also needs `kms:Decrypt`.

## Create a secret

Write it into a file that only you can read, so it isn't in the history of your shell. Then delete the file:

```bash
umask 077
aws secretsmanager create-secret --name shop/prod/db --secret-string file://secret.json --kms-key-id alias/shop-prod
rm secret.json
```

## Let programs read it

People shouldn't print a secret on the screen or put it into a script. Let the program fetch it when it needs it:

| Where | How |
|---|---|
| Your own program | The AWS library for *caching*. It's faster and cheaper than asking each time |
| ECS | Field `secrets` in the task definition |
| EKS | Secrets Store CSI driver with the AWS provider |
| Lambda | The Parameters and Secrets extension |
| CloudFormation | A dynamic reference (`resolve:secretsmanager`) |

Each reading is recorded in [CloudTrail](../../monitoring/cloudtrail/index.md), with the name of the role.

## Secrets Manager or Parameter Store?

| | Secrets Manager | Parameter Store (`SecureString`) |
|---|---|---|
| Automatic change | Yes | No |
| Copy to other Regions | Yes | No |
| Direct access from another account | Yes | Only in the advanced tier |
| Costs | Per secret and request | Free in the standard tier |

## Change passwords automatically

- **RDS and Aurora** can do this themselves: choose *Manage master credentials in AWS Secrets Manager*. There's no Lambda function to take care of.
- **Others**: a Lambda function does it. AWS has templates for common databases.

```bash
aws secretsmanager rotate-secret --secret-id shop/prod/db
aws secretsmanager describe-secret --secret-id shop/prod/db \
  --query '[RotationEnabled,LastRotatedDate,NextRotationDate,VersionIdsToStages]'
```

First test that the program loads the new password without a restart. For systems that can't have an interruption, use the template with **two users** that are changed in turn.

## Rotation fails

Look at the log of the Lambda function. The last step shows where it stopped:

| Last step | Check |
|---|---|
| Nothing at all | May Secrets Manager call the function? |
| `createSecret`, then a timeout | The function can't reach Secrets Manager. [Endpoint](../../networking/vpc-endpoints/index.md) or NAT is missing, or the time limit is too short |
| `setSecret` | The function can't reach the database: security group. Or the old password is already wrong |
| `testSecret` | The new password works, but the user lacks rights, or TLS is needed |

After an error, a version with the label `AWSPENDING` can remain. Solve the cause first, and then start the rotation again.

If a program can't log in after a change, the last password is still stored under the label `AWSPREVIOUS`. Usually the program only has to load the secret again.

## Deleted by mistake

```bash
aws secretsmanager list-secrets --include-planned-deletion --query 'SecretList[?DeletedDate].[Name,DeletedDate]' --output table
aws secretsmanager restore-secret --secret-id shop/prod/db
```

A deleted secret can be recovered for 7 to 30 days, depending on what was chosen. With the option to delete without recovery, it's gone at once. Don't use this.

## Find old ones

```bash
aws secretsmanager list-secrets --query 'SecretList[].[Name,LastAccessedDate,LastChangedDate,RotationEnabled]' --output table
```

Nobody has read it for months? Ask the owner, and then delete it with the longest recovery time.

## Sources

- [Rotation](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)
- [Troubleshoot rotation](https://docs.aws.amazon.com/secretsmanager/latest/userguide/troubleshoot_rotation.html)
- [Delete and restore](https://docs.aws.amazon.com/secretsmanager/latest/userguide/manage_delete-secret.html)

## See also

- [KMS](../kms/index.md)
- [Access keys](../../identity/access-keys/index.md)
