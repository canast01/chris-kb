---
tags:
  - aws
description: "S3 replication: set it up with a role and a rule, copy existing files, check the status, find failed files, and why it isn't a backup."
---
# AWS S3 Replication

<div class="kb-summary">
Replication copies new files to another bucket, in the same or another Region or account. Files from before the rule aren't copied. Without versioning and a lock at the target, it isn't a backup.

*Applies to: Amazon S3 · AWS CLI v2*
</div>

```d2
direction: right

a: "Source bucket\nversioning on"
r: "IAM role"
b: "Target bucket\nversioning on\nother account"
o: "Files from before"
j: "Batch Replication"

a -> b: "new files"
r -> a: "read"
r -> b: "write"
o -> j -> b
```

## Set it up

1. Turn on versioning for both buckets.
2. Create a role that S3 may use. It needs to read the source (`s3:GetReplicationConfiguration`, `s3:ListBucket`, `s3:GetObjectVersionForReplication`, `s3:GetObjectVersionAcl`, `s3:GetObjectVersionTagging`) and write to the target (`s3:ReplicateObject`, `s3:ReplicateDelete`, `s3:ReplicateTags`).
3. Another account: its bucket policy has to allow this role. Also change the owner of the copies, otherwise the target account can't read them.
4. Create the rule:

```json
{
  "Role": "arn:aws:iam::<account-id>:role/s3-replication",
  "Rules": [
    {
      "ID": "all",
      "Status": "Enabled",
      "Priority": 1,
      "Filter": {},
      "DeleteMarkerReplication": { "Status": "Disabled" },
      "Destination": {
        "Bucket": "arn:aws:s3:::<target-bucket>",
        "Account": "<target-account-id>",
        "AccessControlTranslation": { "Owner": "Destination" }
      }
    }
  ]
}
```

```bash
aws s3api put-bucket-replication --bucket <bucket> --replication-configuration file://replication.json
```

For files with KMS encryption, also add `SourceSelectionCriteria` and `EncryptionConfiguration` with the key of the target, and give the role rights to both keys. Otherwise these files are left out.

## What is copied?

| | Copied? |
|---|---|
| New files | Yes |
| Files from before the rule | No. Use **S3 Batch Replication** |
| Deleting a file (delete marker) | Only if you turn it on. Not possible for rules with a tag filter |
| Deleting a certain version | **Never**. This protects from attackers |
| Files that are themselves replicas | Not to a third bucket, unless you use Batch Replication |
| Actions of Lifecycle | No. Each bucket needs its own rules |

## Test it

```bash
aws s3 cp test.txt s3://<bucket>/test.txt
aws s3api head-object --bucket <bucket>        --key test.txt --query ReplicationStatus     # PENDING, then COMPLETED
aws s3api head-object --bucket <target-bucket> --key test.txt --query ReplicationStatus     # REPLICA
```

An empty answer at the source means that no rule fits this file.

## Watch it

Most files arrive within minutes, but there's no promise. With **Replication Time Control** (extra cost), 99.99 % arrive within 15 minutes, and you get metrics:

| Metric | Meaning |
|---|---|
| `ReplicationLatency` | How far behind is the target, in seconds? |
| `BytesPendingReplication` | How much is waiting? |
| `OperationsFailedReplication` | Failed. Set an alarm |

You can also turn on the metrics without Replication Time Control. An event `s3:Replication:OperationFailedReplication` names each failed file.

## Failed files

1. Is versioning still on for both buckets?
2. Does the role have all rights, including those for the KMS keys?
3. Does the policy of the target bucket allow the role?
4. Correct the cause, and then repeat the failed files with Batch Replication. S3 **doesn't** try them again by itself.

## Is it a backup?

A wrong or encrypted file is copied as well. It only becomes a backup with:

- versioning at the target, with old versions kept long enough
- Object Lock at the target
- another account with other administrators
- a restore that was tested

## Sources

- [Replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html)
- [What is replicated?](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-what-is-isnot-replicated.html)
- [Batch Replication](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-batch-replication-batch.html)

## See also

- [S3](../s3/index.md)
- [Backup vaults](../../backup/backup-vaults/index.md)
