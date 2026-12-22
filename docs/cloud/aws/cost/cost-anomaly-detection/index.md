---
tags:
  - aws
description: "AWS Cost Anomaly Detection: set up a monitor and messages, judge an anomaly, and know what it doesn't find."
---
# AWS Cost Anomaly Detection

<div class="kb-summary">
Anomaly detection learns what's normal for you and reports unusual costs. It's free and takes a few minutes to set up. It finds jumps, but not a slow rise.

*Applies to: AWS Cost Anomaly Detection · AWS CLI v2*
</div>

```d2
direction: right

c: "Costs of each service"
m: "Monitor\nlearns the pattern"
n: "Normal"
a: "Anomaly\nwith the likely cause"
s: "Message\nfrom 100 dollars"
f: "Your answer:\nreal or not?"

c -> m
m -> n
m -> a -> s -> f
f -> m: "learns from it"
```

## Set it up

```bash
aws ce create-anomaly-monitor --anomaly-monitor '{"MonitorName":"services","MonitorType":"DIMENSIONAL","MonitorDimension":"SERVICE"}'

aws ce create-anomaly-subscription --anomaly-subscription '{
  "SubscriptionName": "daily", "Frequency": "DAILY",
  "MonitorArnList": ["<monitor-arn>"],
  "Subscribers": [{"Type": "EMAIL", "Address": "team-cloud@example.com"}],
  "ThresholdExpression": {"Dimensions": {"Key": "ANOMALY_TOTAL_IMPACT_ABSOLUTE", "MatchOptions": ["GREATER_THAN_OR_EQUAL"], "Values": ["100"]}}}'
```

- Create it in the management account, then it covers all accounts.
- The monitor for all services is the best start. Others can watch single accounts, tags or cost categories.
- For messages at once (`IMMEDIATE`), you need an SNS topic. Emails come daily or weekly.

## A message came

1. Open the anomaly. It shows the service, the account, the Region and the usage type.
2. Is there an explanation, such as a new project, a load test or a migration?
3. If not, look in [Cost Explorer](../cost-explorer/index.md) and [CloudTrail](../../monitoring/cloudtrail/index.md) for what was created.
4. Unknown servers in an unusual Region? Then think of a [stolen access key](../../identity/access-keys/index.md#a-key-was-published), and act immediately.
5. Mark the anomaly as *accurate* or *not an issue*. The model learns from it.

```bash
aws ce get-anomalies --date-interval StartDate=2026-12-01,EndDate=2026-12-22 \
  --query 'Anomalies[].[AnomalyStartDate,Impact.TotalImpact,RootCauses[0].Service,RootCauses[0].LinkedAccount,RootCauses[0].UsageType]' --output table
```

## What it doesn't find

| Case | Use |
|---|---|
| Costs rise slowly every month | Monthly comparison in Cost Explorer |
| Something has always been too expensive | Cost Optimization Hub |
| A problem within the last hours | A CloudWatch alarm for the cause, for example the number of servers |
| Services without history | [Budget](../budgets/index.md) |

The data comes with a delay of up to 24 hours.

## Sources

- [Anomaly detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html)
- [Get started](https://docs.aws.amazon.com/cost-management/latest/userguide/getting-started-ad.html)

## See also

- [Budgets](../budgets/index.md)
- [Cost Explorer](../cost-explorer/index.md)
