---
tags:
  - aws
description: "Amazon S3: storage classes with minimum times, safe default settings, Access Denied step by step, restoring deleted files, and unexpected costs."
---
# AWS S3

<div class="kb-summary">
S3 stores files (objects) in buckets. Nearly all trouble has three causes: access rules, deleted files without versioning, and a storage class that doesn't fit.

*Applies to: Amazon S3 · AWS CLI v2*
</div>

```d2
direction: down

r: "Request"
b: "Block Public Access"
d: "Deny in any policy?"
a: "Allow in IAM or\nbucket policy?"
k: "Right to use\nthe KMS key?"
ok: "Allowed"
no: "403 Access Denied"

r -> b -> d
d -> no: "yes"
d -> a: "no"
a -> no: "no"
a -> k: "yes"
k -> ok: "yes"
k -> no: "no"
```

## Storage classes

| Class | Name in the CLI | Minimum time | Reading |
|---|---|---|---|
| Standard | `STANDARD` | None | Immediately |
| Intelligent-Tiering | `INTELLIGENT_TIERING` | None | Immediately. Moves files by itself |
| Standard-IA | `STANDARD_IA` | 30 days | Immediately, with a fee |
| One Zone-IA | `ONEZONE_IA` | 30 days | Immediately. Lost if the zone is destroyed |
| Glacier Instant Retrieval | `GLACIER_IR` | 90 days | Immediately, with a higher fee |
| Glacier Flexible Retrieval | `GLACIER` | 90 days | Minutes to hours |
| Glacier Deep Archive | `DEEP_ARCHIVE` | 180 days | 12 to 48 hours |

If you delete a file earlier, you still pay for the minimum time. The IA classes count each file as at least 128 KB, so they're bad for many small files.

If you don't know how often the files are read, take Intelligent-Tiering.

## Create a bucket

New buckets are private and encrypted. You still have to turn on versioning:

```bash
aws s3api create-bucket --bucket <bucket> --region eu-west-1 --create-bucket-configuration LocationConstraint=eu-west-1
aws s3api put-bucket-versioning --bucket <bucket> --versioning-configuration Status=Enabled
aws s3api get-public-access-block --bucket <bucket>          # all four values should be true
```

Turn on Block Public Access for the **whole account** too. For websites, use CloudFront in front of a private bucket.

## Access Denied (403)

1. Who am I? `aws sts get-caller-identity`
2. Is it the right bucket and the right name? Without the right `s3:ListBucket`, a missing file also gives 403 instead of 404.
3. Does the IAM policy contain both? `arn:aws:s3:::bucket` for the list, and `arn:aws:s3:::bucket/*` for the files.
4. Does the bucket policy have a `Deny`, for example for requests without a certain VPC endpoint? `aws s3api get-bucket-policy --bucket <bucket> --query Policy --output text | jq .`
5. Is the file encrypted with KMS? Then you also need `kms:Decrypt`, or `kms:GenerateDataKey` for writing.
6. Another account? Then **both** sides have to allow it.
7. Is there a rule in the organization ([SCP](../../governance/service-control-policies/index.md)) or in the VPC endpoint?

The message often says which kind of policy was the reason.

## Get a deleted file back

With versioning, deleting only adds a *delete marker*. Remove it, and the file is there again:

```bash
aws s3api list-object-versions --bucket <bucket> --prefix <file> \
  --query '{Versions:Versions[].[VersionId,LastModified,IsLatest],Markers:DeleteMarkers[].[VersionId,LastModified]}'
aws s3api delete-object --bucket <bucket> --key <file> --version-id <version-id-of-the-delete-marker>
```

Without versioning, the file is gone. Only a [replica](../s3-replication/index.md) or a backup helps.

Against ransomware, use **Object Lock**: files can't be changed or deleted until a date. In compliance mode, not even the root user can, so test with one day first.

## Copy files

```bash
aws s3 sync ./folder s3://<bucket>/folder --dryrun     # always look first
aws s3 sync ./folder s3://<bucket>/folder
```

!!! warning "`--delete` removes files at the target"
    With `sync --delete`, everything that's missing in the source is deleted at the target. An empty or wrong source folder clears the bucket.

## Too expensive?

| Cause | Find it |
|---|---|
| Old versions | Storage Lens, or the metric `BucketSizeBytes`. Solution: [Lifecycle](../s3-lifecycle/index.md) |
| Unfinished uploads | `aws s3api list-multipart-uploads --bucket <bucket>` |
| Traffic through a NAT gateway | Create a free [gateway endpoint](../../networking/vpc-endpoints/index.md) |
| Very many small requests | Cost Explorer by *usage type* |

## Speed

At least 3,500 writes and 5,500 reads per second for each prefix are possible. For `503 Slow Down`, try again with longer and longer pauses, and spread the files over several prefixes.

## Sources

- [Storage classes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html)
- [Access Denied](https://docs.aws.amazon.com/AmazonS3/latest/userguide/troubleshoot-403-errors.html)
- [Performance](https://docs.aws.amazon.com/AmazonS3/latest/userguide/optimizing-performance.html)

## See also

- [S3 commands](../../cli-reference/s3/index.md)
- [S3 Lifecycle](../s3-lifecycle/index.md)
