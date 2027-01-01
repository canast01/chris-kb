---
tags:
  - ai
  - aws
description: "Watch Amazon Bedrock with CloudWatch: the right metric names, an alarm for throttling, invocation logs and their risks, and what to check for cost."
---
# Bedrock Monitoring

<div class="kb-summary">
Is it working, is it slow, and what does it cost?

*Applies to: Amazon Bedrock*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Calls to Bedrock"
b: "CloudWatch:\nnumbers, always on"
c: "CloudTrail:\nwho did what"
d: "Invocation log:\nquestions and answers,\noff by default"
a -> b
a -> c
a -> d
```

## The numbers

Namespace `AWS/Bedrock`, for each `ModelId`:

| Metric | Shows |
|---|---|
| `Invocations` | Calls that Bedrock accepted |
| `InvocationThrottles` | Refused because there were **too many** |
| `InvocationClientErrors` | Your mistake: rights, wrong input, quota |
| `InvocationServerErrors` | Problem at AWS |
| `InvocationLatency` | Time until the last word |
| `TimeToFirstToken` | Time until the first word, for streaming |
| `InputTokenCount`, `OutputTokenCount` | **What you pay for** |

Long answers take longer. So look at latency **together with** the number of output tokens.

## Alarm for too many calls

```bash
aws cloudwatch put-metric-alarm --alarm-name bedrock-throttles \
  --namespace AWS/Bedrock --metric-name InvocationThrottles \
  --dimensions Name=ModelId,Value=<model-id> \
  --statistic Sum --period 300 --evaluation-periods 1 \
  --threshold 10 --comparison-operator GreaterThanThreshold \
  --treat-missing-data notBreaching \
  --alarm-actions <sns-topic-arn>
```

**Too many throttles?** Wait longer between tries, spread the calls, or ask for a higher quota.

## Log questions and answers

This is **off** by default. Think first:

!!! warning "These logs hold everything people type"
    That can be personal data and passwords. Clear it with data protection, limit who can read them, and set an end date for storage.

```bash
aws bedrock get-model-invocation-logging-configuration      # what is set now?

aws bedrock put-model-invocation-logging-configuration --logging-config '{
  "s3Config": {"bucketName": "<bucket>", "keyPrefix": "bedrock"},
  "textDataDeliveryEnabled": true,
  "imageDataDeliveryEnabled": false,
  "embeddingDataDeliveryEnabled": false
}'
```

It counts for the whole account in this Region, and **replaces** the old setting. The bucket must be in the same account and Region. Texts above 100 KB are only kept in S3.

## Cost

- **AWS Budgets:** set an alert before you start.
- Cost Explorer: filter by Bedrock. *Application inference profiles* with tags show the cost of each application.
- Set `maxTokens` in each call.

Sources: [metrics](https://docs.aws.amazon.com/bedrock/latest/userguide/monitoring-runtime-metrics.html), [invocation log](https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html)

## See also

- [Model access](../model-access/index.md)
- [Security](../security/index.md)
