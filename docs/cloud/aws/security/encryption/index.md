---
tags:
  - aws
  - security
description: "Encrypt data in AWS: defaults for EBS and S3, find what is not encrypted, encrypt an existing volume or database, and require TLS."
---
# AWS Encryption

<div class="kb-summary">
Turn on encryption by default, so nobody has to think about it. Existing volumes and databases can't be encrypted in place. They have to be copied.

*Applies to: Amazon EBS, S3, RDS, EFS · AWS KMS · AWS CLI v2*
</div>

```d2
direction: right

o: "Old volume or database\nnot encrypted"
s: "Snapshot"
c: "Copy of the snapshot\nwith a KMS key"
n: "New volume or database\nencrypted"

o -> s -> c -> n
```

## Before you begin

- Decide on the [kind of key](../../security/kms/index.md#which-kind-of-key). For backups in another account, you need your own key.
- Plan an interruption for existing databases.

## Default settings

| Service | Default | What to do |
|---|---|---|
| S3 | New files are always encrypted (SSE-S3) | Use your own key only if you need it, with *Bucket Keys* |
| EBS | **Off** in most accounts | Turn it on in each Region |
| RDS, EFS | Selected when you create it | Set it in the Terraform module |
| DynamoDB, SQS | Always encrypted | Nothing |

```bash
aws ec2 get-ebs-encryption-by-default
aws ec2 enable-ebs-encryption-by-default
aws ec2 modify-ebs-default-kms-key-id --kms-key-id alias/<your-key>
```

With your own key, the Auto Scaling role needs rights for it. Otherwise new servers stop right after the start.

## What isn't encrypted?

```bash
aws ec2 describe-volumes --filters Name=encrypted,Values=false --query 'Volumes[].[VolumeId,Size,State]' --output table
aws rds describe-db-instances --query 'DBInstances[?!StorageEncrypted].[DBInstanceIdentifier,Engine]' --output table
aws efs describe-file-systems --query 'FileSystems[?!Encrypted].[FileSystemId,Name]' --output table
```

## Encrypt an existing volume

1. Stop the server, and create a snapshot.
2. Create a new volume from it, with `--encrypted --kms-key-id <key>`, in the same zone.
3. Detach the old volume, and attach the new one under the **same device name**.
4. Start and test. Keep the old volume for some weeks.

## Encrypt an existing database

```bash
aws rds create-db-snapshot --db-instance-identifier shop --db-snapshot-identifier shop-plain
aws rds wait db-snapshot-available --db-snapshot-identifier shop-plain
aws rds copy-db-snapshot --source-db-snapshot-identifier shop-plain --target-db-snapshot-identifier shop-encrypted --kms-key-id <key>
aws rds wait db-snapshot-available --db-snapshot-identifier shop-encrypted
aws rds restore-db-instance-from-db-snapshot --db-instance-identifier shop-new --db-snapshot-identifier shop-encrypted \
  --db-subnet-group-name <subnet-group> --vpc-security-group-ids <group-id> --db-parameter-group-name <parameter-group>
```

Stop the application **before** the snapshot. Everything that's written later isn't in the new database. If that takes too long, use AWS DMS to copy the changes too. Without the last options, the new database gets default settings.

## Require TLS

| Service | Setting |
|---|---|
| S3 | Bucket policy with `Deny` if `aws:SecureTransport` is `false` |
| RDS for MySQL | Parameter `require_secure_transport` = 1 |
| RDS for PostgreSQL | Parameter `rds.force_ssl` = 1. The default from version 15 on |
| Load balancer | A current TLS policy, and port 80 only redirects |
| EFS | Mount with `-o tls` |

First find out which clients still connect without TLS. The programs also need the [RDS certificates](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html).

## Secrets in EKS

Clusters with Kubernetes 1.28 or later encrypt all data of the API by default. A key of your own can be added, but not removed again.

## Sources

- [EBS encryption](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-encryption.html)
- [RDS encryption](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html)
- [EKS encryption](https://docs.aws.amazon.com/eks/latest/userguide/envelope-encryption.html)

## See also

- [KMS](../kms/index.md)
- [Certificate Manager](../certificate-manager/index.md)
