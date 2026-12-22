---
tags:
  - aws
description: "S3 Lifecycle: a safe example that clears old versions and unfinished uploads, rules for moving to cheaper classes, and why files are still there."
---
# AWS S3 Lifecycle

<div class="kb-summary">
Lifecycle rules move files to cheaper classes or delete them after a number of days. They can't ask you first, so test each rule on a small folder.

*Applies to: Amazon S3 · AWS CLI v2*
</div>

```d2
direction: right

n: "Standard"
i: "Standard-IA"
g: "Glacier\nFlexible Retrieval"
d: "Deep Archive"
x: "Deleted"

n -> i: "30 days"
i -> g: "90 days"
g -> d: "180 days"
d -> x: "7 years"
```

Files only move in this direction. To bring one back, copy it.

## A good start for every bucket

These two rules don't touch current files. They remove what most people forget:

```json
{
  "Rules": [
    {
      "ID": "unfinished-uploads",
      "Status": "Enabled",
      "Filter": {},
      "AbortIncompleteMultipartUpload": { "DaysAfterInitiation": 7 }
    },
    {
      "ID": "old-versions",
      "Status": "Enabled",
      "Filter": {},
      "NoncurrentVersionExpiration": { "NoncurrentDays": 90, "NewerNoncurrentVersions": 3 },
      "Expiration": { "ExpiredObjectDeleteMarker": true }
    }
  ]
}
```

This keeps the three newest old versions, and deletes others 90 days after they were replaced.

## Archive logs

```json
{
  "ID": "logs",
  "Status": "Enabled",
  "Filter": { "Prefix": "logs/" },
  "Transitions": [
    { "Days": 30, "StorageClass": "STANDARD_IA" },
    { "Days": 90, "StorageClass": "GLACIER" }
  ],
  "Expiration": { "Days": 365 }
}
```

## Put it in place

!!! danger "The command replaces all rules"
    `put-bucket-lifecycle-configuration` overwrites the **complete** configuration. Save the old one, add your rule, and send everything.

```bash
aws s3api get-bucket-lifecycle-configuration --bucket <bucket> > lifecycle-old.json
aws s3api put-bucket-lifecycle-configuration --bucket <bucket> --lifecycle-configuration file://lifecycle.json
aws s3api get-bucket-lifecycle-configuration --bucket <bucket>

# What will happen to this file?
aws s3api head-object --bucket <bucket> --key <file> --query Expiration
```

An empty filter means the whole bucket. First test with a prefix such as `test/`.

## Rules to know

- Files under **128 KB** aren't moved by default since September 2024, because it costs more than it saves. Configurations from before keep the old behavior until you change them.
- Each move costs a request fee. With millions of small files, that can be more than the saving.
- Classes have a [minimum time](../s3/index.md#storage-classes). Two moves in one rule need enough days between them.
- With versioning, `Expiration` only adds a delete marker. The data stays until `NoncurrentVersionExpiration`.
- Object Lock is stronger than Lifecycle.

## Files are still there

| Cause | Explanation |
|---|---|
| Too early | Rules run once a day, and the work can take longer. You don't pay for files that should already be deleted |
| Old versions | The rule for old versions is missing |
| Filter | Prefix without a slash at the beginning: `logs/`, not `/logs/` |
| Too small | Under 128 KB |
| Replication | Files with the status `Pending` or `Failed` aren't moved |

To clear a very large bucket, a rule that deletes after 1 day is cheaper and simpler than a script.

## Read an archived file

```bash
aws s3api restore-object --bucket <bucket> --key <file> \
  --restore-request '{"Days":7,"GlacierJobParameters":{"Tier":"Standard"}}'
aws s3api head-object --bucket <bucket> --key <file> --query Restore
```

`ongoing-request="false"` means that it's ready. The copy disappears again after 7 days.

## Sources

- [Moving files with Lifecycle](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-transition-general-considerations.html)
- [Examples](https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-configuration-examples.html)
- [Restore an archived file](https://docs.aws.amazon.com/AmazonS3/latest/userguide/restoring-objects.html)

## See also

- [S3](../s3/index.md)
- [S3 replication](../s3-replication/index.md)
