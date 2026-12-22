---
tags:
  - aws
description: "AWS CloudTrail: find who deleted or changed something, set up a trail for all accounts, search old events with Athena, and protect the logs."
---
# AWS CloudTrail

<div class="kb-summary">
CloudTrail records who did what in AWS. The last 90 days are there without any setup. For everything older, you need a trail that writes to S3, and you have to create it before you need it.

*Applies to: AWS CloudTrail · AWS CLI v2*
</div>

```d2
direction: right

u: "Person, program\nor service"
a: "AWS API"
h: "Event history\n90 days, free"
t: "Trail of the\norganization"
s: "S3 in the log account\nlocked"
q: "Athena"
w: "CloudWatch Logs\nor EventBridge: alarms"

u -> a
a -> h
a -> t -> s -> q
t -> w
```

## Who was it?

```bash
# Who deleted this security group?
aws cloudtrail lookup-events --lookup-attributes AttributeKey=ResourceName,AttributeValue=<resource-id> \
  --query 'Events[].[EventTime,EventName,Username]' --output table

# Who stopped servers?
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventName,AttributeValue=StopInstances \
  --start-time 2026-12-01 --query 'Events[].CloudTrailEvent' --output text | jq -r '[.eventTime,.userIdentity.arn,.sourceIPAddress] | @tsv'
```

- Search in the **right Region**. IAM and other worldwide services are in `us-east-1`.
- You can only use one search attribute at a time.
- Events appear after some minutes, not at once.

## Read an event

| Field | Meaning |
|---|---|
| `userIdentity.arn` | Who. With a role, the name after the last `/` is often the person |
| `eventName`, `eventSource` | What, and in which service |
| `sourceIPAddress` | From where. A service name such as `autoscaling.amazonaws.com` means that AWS did it for you |
| `userAgent` | Console, CLI, Terraform … |
| `errorCode` | `AccessDenied` and others. Empty means that it worked |
| `requestParameters` | The details |

## Set up a trail

Create **one** trail for the whole organization and all Regions, with a bucket in the log account:

```bash
aws cloudtrail create-trail --name org-trail --s3-bucket-name <bucket> \
  --is-organization-trail --is-multi-region-trail --enable-log-file-validation --kms-key-id <key-arn>
aws cloudtrail start-logging --name org-trail
aws cloudtrail get-trail-status --name org-trail --query '[IsLogging,LatestDeliveryTime,LatestDeliveryError]'
```

The first copy of the management events is free. A second trail costs money, so look for old ones: `aws cloudtrail describe-trails --query 'trailList[].[Name,HomeRegion,IsMultiRegionTrail,S3BucketName]' --output table`.

## Data events

Reading and writing files in S3, and running Lambda functions, isn't recorded at first. These *data events* cost money and there can be very many. Turn them on for buckets with sensitive data, not for everything.

## Older than 90 days

Search the files in S3 with **Athena**. In the console, under *Event history*, there's a button to create the table.

```sql
SELECT eventtime, useridentity.arn, sourceipaddress, requestparameters
FROM   cloudtrail_logs
WHERE  eventname = 'DeleteBucket'
  AND  eventtime BETWEEN '2026-06-01' AND '2026-07-01'
ORDER  BY eventtime;
```

Use a table with partitions by date, otherwise each search reads everything and costs more.

!!! note "CloudTrail Lake"
    CloudTrail Lake has been [closed to new customers](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-lake-service-availability-change.html) since May 31, 2026. AWS recommends CloudWatch instead. Existing customers can continue to use it.

## Protect the logs

- A bucket in a separate account, with Object Lock
- An [SCP](../../governance/service-control-policies/index.md) that forbids stopping the trail
- Check that nobody changed the files:

```bash
aws cloudtrail validate-logs --trail-arn <trail-arn> --start-time 2026-12-01T00:00:00Z
```

## Events that deserve an alarm

`ConsoleLogin` of the root user, `StopLogging`, `DeleteTrail`, `CreateAccessKey`, `CreateUser`, `PutBucketPolicy`, `ScheduleKeyDeletion`, `AuthorizeSecurityGroupIngress` with `0.0.0.0/0`. Create them with [EventBridge](../eventbridge/index.md).

## Sources

- [CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html)
- [Fields of an event](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html)
- [Athena and CloudTrail](https://docs.aws.amazon.com/athena/latest/ug/cloudtrail-logs.html)

## See also

- [AWS Config](../../governance/aws-config/index.md)
- [IAM policies: Access Denied](../../identity/iam-policies/index.md#access-denied)
