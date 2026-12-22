---
tags:
  - aws
description: "AWS CLI for CloudWatch: read metrics, show alarms and their history, test an alarm, and search logs from the command line."
---
# CloudWatch with the AWS CLI

<div class="kb-summary">
Metrics and alarms belong to `aws cloudwatch`, and logs to `aws logs`. For a quick look at a log, `aws logs tail` is the best command.

*Applies to: AWS CLI v2 · Amazon CloudWatch*
</div>

```d2
direction: right

m: "aws cloudwatch\nmetrics, alarms"
l: "aws logs\nlog groups"
e: "aws events\nrules"

m -> l: "alarm is red:\nread the log"
m -> e: "react to it"
```

## Alarms

```bash
# What's red now?
aws cloudwatch describe-alarms --state-value ALARM --query 'MetricAlarms[].[AlarmName,StateUpdatedTimestamp,StateReason]' --output table

# What happened last night?
aws cloudwatch describe-alarm-history --history-item-type StateUpdate --start-date <start> --end-date <end> \
  --query 'AlarmHistoryItems[].[Timestamp,AlarmName,HistorySummary]' --output table

# Without data, or turned off
aws cloudwatch describe-alarms --state-value INSUFFICIENT_DATA --query 'MetricAlarms[].AlarmName'
aws cloudwatch describe-alarms --query 'MetricAlarms[?ActionsEnabled==`false`].AlarmName'
```

## Metrics

```bash
# Exact name and dimensions
aws cloudwatch list-metrics --namespace CWAgent --metric-name disk_used_percent --query 'Metrics[].Dimensions'

# The last hour. Linux:
START=$(date -u -d '1 hour ago' +%FT%TZ)
# macOS:
START=$(date -u -v-1H +%FT%TZ)

aws cloudwatch get-metric-statistics --namespace AWS/EC2 --metric-name CPUUtilization \
  --dimensions Name=InstanceId,Value=<instance-id> --start-time $START --end-time $(date -u +%FT%TZ) \
  --period 300 --statistics Average Maximum --query 'sort_by(Datapoints,&Timestamp)[].[Timestamp,Average,Maximum]' --output table
```

An empty answer mostly means that a dimension is missing or the period is too short.

## Send your own value

```bash
aws cloudwatch put-metric-data --namespace Shop --metric-name OpenOrders --value 42 --dimensions environment=prod
```

## Logs

```bash
aws logs tail /app/shop --since 30m --follow
aws logs tail /app/shop --since 1d --filter-pattern '"timeout"' --format short

# Search with Logs Insights
Q=$(aws logs start-query --log-group-name /app/shop --start-time <unix-time> --end-time <unix-time> \
  --query-string 'filter @message like /ERROR/ | stats count(*) by bin(1h)' --query queryId --output text)
sleep 5; aws logs get-query-results --query-id "$Q"
```

## Errors

| Message | Meaning |
|---|---|
| `InvalidParameterCombination … exceeds the limit of 1440` | Too many points. Choose a longer period or a shorter time |
| `ResourceNotFoundException` for logs | Wrong name or Region. Names begin with `/` in many cases |
| `Throttling` | Too many calls. Use `get-metric-data` for many metrics at once |

## Sources

- [aws cloudwatch](https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/)
- [aws logs](https://docs.aws.amazon.com/cli/latest/reference/logs/)

## See also

- [CloudWatch alarms](../../monitoring/cloudwatch-alarms/index.md)
- [CloudWatch Logs](../../monitoring/cloudwatch-logs/index.md)
