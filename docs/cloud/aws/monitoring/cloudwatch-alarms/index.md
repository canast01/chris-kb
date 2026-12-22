---
tags:
  - aws
description: "CloudWatch alarms: create alarms that aren't annoying, missing data, INSUFFICIENT_DATA, alarms without a message, and a maintenance window."
---
# AWS CloudWatch Alarms

<div class="kb-summary">
A good alarm means that somebody has to do something now. If nobody has to act, it's a report. Test every alarm once, because a wrong address or right is only noticed when it matters.

*Applies to: Amazon CloudWatch · Amazon SNS · AWS CLI v2*
</div>

```d2
direction: right

m: "Metric"
o: "OK"
a: "ALARM"
i: "INSUFFICIENT_DATA"
s: "SNS topic"
p: "Email, chat, on-call"

m -> o: "below the limit"
m -> a: "above the limit\n3 of 5 times"
m -> i: "no data"
a -> s -> p
```

## Create an alarm

```bash
aws cloudwatch put-metric-alarm --alarm-name "web-01 disk full" \
  --alarm-description "Disk above 85 percent. Guide: https://wiki.example.com/disk" \
  --namespace CWAgent --metric-name disk_used_percent \
  --dimensions Name=InstanceId,Value=<instance-id> Name=path,Value=/ Name=fstype,Value=xfs \
  --statistic Average --period 300 --evaluation-periods 5 --datapoints-to-alarm 3 \
  --threshold 85 --comparison-operator GreaterThanThreshold \
  --treat-missing-data breaching \
  --alarm-actions <sns-topic-arn> --ok-actions <sns-topic-arn>
```

The dimensions have to match **exactly**. Copy them from `aws cloudwatch list-metrics --namespace CWAgent --metric-name disk_used_percent`.

## Test it

```bash
aws cloudwatch set-alarm-state --alarm-name "web-01 disk full" --state-value ALARM --state-reason "Test"
```

Did the message arrive? The alarm goes back by itself with the next check.

## What about missing data?

| Setting | Meaning | Use |
|---|---|---|
| `missing` (default) | Becomes `INSUFFICIENT_DATA` if all values are missing | |
| `breaching` | Counts as bad | A server or agent that should always send |
| `notBreaching` | Counts as good | Error counters, which only send when there are errors |
| `ignore` | Keeps the state | |

## INSUFFICIENT_DATA doesn't go away

1. Does the metric exist with exactly these dimensions? A typing mistake doesn't give an error.
2. Is the period shorter than the interval of the metric? EC2 without detailed monitoring sends every 5 minutes, so 60 seconds are too short.
3. Is the server stopped, or the [agent](../cloudwatch/index.md#metrics-of-the-agent-are-missing) dead?
4. Is the unit right? Leave out `--unit`.

## The alarm is red, but no message came

```bash
aws cloudwatch describe-alarm-history --alarm-name "<alarm>" --history-item-type Action \
  --query 'AlarmHistoryItems[].[Timestamp,HistorySummary]' --output table
aws sns list-subscriptions-by-topic --topic-arn <sns-topic-arn> --query 'Subscriptions[].[Protocol,Endpoint,SubscriptionArn]' --output table
```

| Finding | Cause |
|---|---|
| `PendingConfirmation` | Nobody clicked the link in the confirmation email |
| Action failed | The topic is encrypted with the key `alias/aws/sns`. CloudWatch can't use it. Use your own KMS key that allows `cloudwatch.amazonaws.com` |
| No action in the history | Actions are turned off, or the alarm was red all the time. A message only comes when the state **changes** |

## Fewer false alarms

- Use "3 of 5" instead of a single value.
- Watch what users feel (errors, response time) rather than each CPU.
- Combine alarms with a **composite alarm**: only call somebody if errors **and** response time are bad.
- Use *anomaly detection* for values with a daily pattern.
- Delete alarms that nobody reacted to in the last three months.

## During maintenance

```bash
aws cloudwatch disable-alarm-actions --alarm-names "<alarm-1>" "<alarm-2>"
# … work …
aws cloudwatch enable-alarm-actions --alarm-names "<alarm-1>" "<alarm-2>"

# Did somebody forget one?
aws cloudwatch describe-alarms --query 'MetricAlarms[?ActionsEnabled==`false`].AlarmName'
```

## Sources

- [Alarms](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html)
- [INSUFFICIENT_DATA](https://repost.aws/knowledge-center/cloudwatch-alarm-insufficient-data-state)
- [Settings for missing data](https://aws.amazon.com/blogs/mt/elevating-your-aws-observability-unlocking-the-power-of-amazon-cloudwatch-alarms/)

## See also

- [CloudWatch](../cloudwatch/index.md)
- [EventBridge](../eventbridge/index.md)
