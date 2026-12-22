---
tags:
  - aws
description: "CloudWatch Logs: watch and search logs, useful Logs Insights queries, set a retention time, find expensive log groups, and missing logs."
---
# AWS CloudWatch Logs

<div class="kb-summary">
CloudWatch Logs collects the logs of servers, containers and Lambda. New log groups are kept forever, so set a retention time. Most of the costs come from writing, not from storing.

*Applies to: Amazon CloudWatch Logs · AWS CLI v2*
</div>

```d2
direction: right

s: "Agent, Lambda,\ncontainers"
g: "Log group\n/app/shop"
t: "Log streams\none per server"
i: "Logs Insights\nsearch"
f: "Metric filter\ncount errors"
a: "Alarm"
x: "S3 or other systems"

s -> g -> t
g -> i
g -> f -> a
g -> x: "subscription"
```

## Watch and search

```bash
aws logs tail /app/shop --since 1h --follow
aws logs tail /app/shop --since 1h --filter-pattern '"ERROR"'
```

For larger searches, use **Logs Insights** in the console:

```text
fields @timestamp, @logStream, @message
| filter @message like /(?i)error|exception/
| sort @timestamp desc
| limit 100
```

```text
filter @message like /ERROR/
| stats count(*) as errors by bin(5m)
```

Lambda: the slowest runs, and those with too much memory.

```text
filter @type = "REPORT"
| stats max(@duration) as ms, max(@maxMemoryUsed)/1000/1000 as used_mb, max(@memorySize)/1000/1000 as given_mb by @log
```

You pay for the data that is searched. So choose a short time and only the right log groups.

## Set a retention time

```bash
# Groups that are kept forever, the largest first
aws logs describe-log-groups --query 'reverse(sort_by(logGroups[?!retentionInDays],&storedBytes))[:20].[logGroupName,storedBytes]' --output table

aws logs put-retention-policy --log-group-name /app/shop --retention-in-days 30
```

!!! warning "This deletes old logs"
    Everything older than the new time is deleted. Ask first how long the logs have to be kept, for example for audits.

## Lower the costs

Which group writes the most? In CloudWatch, look at the metric `IncomingBytes` in the namespace `AWS/Logs`, for each log group.

- Turn off debug logs in production.
- Choose the class **Infrequent Access** for logs that you rarely read. Writing costs about half. But metric filters, subscriptions and live tail don't work.
- The class can only be chosen when the group is **created**.
- Send logs that are only kept for audits to S3 directly, for example [flow logs](../../networking/vpc-flow-logs/index.md).

## Alarm for a word in the log

```bash
aws logs put-metric-filter --log-group-name /app/shop --filter-name errors --filter-pattern '"ERROR"' \
  --metric-transformations metricName=ShopErrors,metricNamespace=Shop,metricValue=1,defaultValue=0
```

Then create an [alarm](../cloudwatch-alarms/index.md) for the metric. A filter only counts new lines, not old ones.

## Logs are missing

| Source | Check |
|---|---|
| Server | [Agent](../cloudwatch/index.md#metrics-of-the-agent-are-missing): is it running, does the path in the configuration match, may it read the file? |
| Lambda | The role needs `AWSLambdaBasicExecutionRole` |
| ECS | Log driver `awslogs`, and the execution role may write logs |
| Private subnet | Endpoint `logs` or NAT |
| Encrypted group | The KMS key has to allow the service `logs.<region>.amazonaws.com` |
| Lines at the wrong time | Clock and time format in the agent configuration |

## Private data

Don't write passwords, tokens or personal data into logs. A *data protection policy* can hide known patterns, but not everything.

## Sources

- [Query language](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html)
- [Log classes](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CloudWatch_Logs_Log_Classes.html)
- [Lower the costs](https://aws.amazon.com/blogs/mt/a-practical-guide-to-amazon-cloudwatch-logs-cost-optimization/)

## See also

- [CloudWatch](../cloudwatch/index.md)
- [CloudTrail](../cloudtrail/index.md)
