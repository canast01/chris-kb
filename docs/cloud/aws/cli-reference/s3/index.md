---
tags:
  - aws
description: "AWS CLI for S3: list and copy files, sync safely with dryrun, temporary links, versions, public access check, and errors."
---
# S3 with the AWS CLI

<div class="kb-summary">
`aws s3` is for copying files, and `aws s3api` for settings. Run `sync` with `--dryrun` first. With `--delete`, it removes everything at the target that's missing at the source.

*Applies to: AWS CLI v2 · Amazon S3*
</div>

```d2
direction: right

l: "Local folder"
b: "Bucket"
c: "Other bucket"

l -> b: "aws s3 cp, sync"
b -> l: "aws s3 cp, sync"
b -> c: "aws s3 sync"
```

## List and copy

```bash
aws s3 ls
aws s3 ls s3://<bucket>/reports/ --recursive --human-readable --summarize | tail -3

aws s3 cp report.csv s3://<bucket>/reports/
aws s3 cp s3://<bucket>/reports/ ./reports --recursive --exclude '*' --include '*.csv'
```

## Sync

```bash
aws s3 sync ./site s3://<bucket>/site --dryrun     # only shows what would happen
aws s3 sync ./site s3://<bucket>/site
```

!!! danger "`--delete` with an empty source deletes everything"
    If the source folder is empty or isn't mounted, all files at the target are removed. Turn on versioning before you use `--delete`, and always look at the output of `--dryrun`.

`sync` compares size and time, not the content.

## Settings of a bucket

```bash
aws s3api get-bucket-location --bucket <bucket>
aws s3api get-bucket-versioning --bucket <bucket>
aws s3api get-bucket-encryption --bucket <bucket>
aws s3api get-bucket-lifecycle-configuration --bucket <bucket>
aws s3api get-public-access-block --bucket <bucket>
aws s3api get-bucket-policy-status --bucket <bucket>        # IsPublic?
```

An error such as `NoSuchLifecycleConfiguration` only means that nothing is set.

## Bring back a deleted file

With versioning, a delete only sets a marker. Remove the marker, and the file is back:

```bash
aws s3api list-object-versions --bucket <bucket> --prefix reports/jan.csv \
  --query '{Versions:Versions[].[VersionId,LastModified,IsLatest],Markers:DeleteMarkers[].[VersionId,LastModified,IsLatest]}'
aws s3api delete-object --bucket <bucket> --key reports/jan.csv --version-id <version-id-of-the-marker>
```

Check the ID twice. With the ID of a real version, you delete this version for good.

## Temporary link

```bash
aws s3 presign s3://<bucket>/reports/jan.csv --expires-in 3600
```

Anybody with this link can load the file. If you signed in with a role, the link ends with your session at the latest.

## How large is the bucket?

`aws s3 ls --summarize` is slow and costs requests with millions of files. Better use the metric, which is updated once a day:

```bash
aws cloudwatch get-metric-statistics --namespace AWS/S3 --metric-name BucketSizeBytes \
  --dimensions Name=BucketName,Value=<bucket> Name=StorageType,Value=StandardStorage \
  --start-time <two-days-ago> --end-time <now> --period 86400 --statistics Average --query 'Datapoints[].Average'
```

## Errors

| Message | Meaning |
|---|---|
| `AccessDenied` | See [S3](../../storage/s3/index.md). With your own KMS key, also check the rights for the key |
| `403` on `HeadObject` | Can also mean that the file doesn't exist, if you may not list the bucket |
| `PermanentRedirect` | Wrong Region |
| `InvalidObjectState` | The file is in Glacier. Restore it first |
| `SlowDown` | Too many requests for one prefix |

## Sources

- [aws s3](https://docs.aws.amazon.com/cli/latest/reference/s3/)
- [aws s3 sync](https://docs.aws.amazon.com/cli/latest/reference/s3/sync.html)

## See also

- [S3](../../storage/s3/index.md)
- [S3 lifecycle](../../storage/s3-lifecycle/index.md)
