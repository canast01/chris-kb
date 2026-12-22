---
tags:
  - aws
description: "AWS Budgets: create a budget with warnings, why the warning can come late, automatic actions, and why a budget isn't a limit."
---
# AWS Budgets

<div class="kb-summary">
A budget warns you, but it doesn't stop anything. The data is some hours old, so a mistake can already have cost a lot when the message comes. Use the forecast as a warning too.

*Applies to: AWS Budgets · AWS CLI v2*
</div>

```d2
direction: right

c: "Costs\nupdated up to\n3 times a day"
b: "Budget\n1,000 per month"
f: "Forecast above 100 %"
e: "50 % and 80 % used"
m: "Message to the team"
a: "Action\nif you want it"

c -> b
b -> e -> m
b -> f -> m
f -> a
```

## Create one

```bash
cat > budget.json <<'JSON'
{ "BudgetName": "shop-prod", "BudgetLimit": { "Amount": "1000", "Unit": "USD" },
  "TimeUnit": "MONTHLY", "BudgetType": "COST" }
JSON
cat > alerts.json <<'JSON'
[ { "Notification": { "NotificationType": "ACTUAL", "ComparisonOperator": "GREATER_THAN", "Threshold": 80 },
    "Subscribers": [ { "SubscriptionType": "EMAIL", "Address": "team-shop@example.com" } ] },
  { "Notification": { "NotificationType": "FORECASTED", "ComparisonOperator": "GREATER_THAN", "Threshold": 100 },
    "Subscribers": [ { "SubscriptionType": "EMAIL", "Address": "team-shop@example.com" } ] } ]
JSON
aws budgets create-budget --account-id <account-id> --budget file://budget.json --notifications-with-subscribers file://alerts.json
```

## Which budgets?

| Budget | For |
|---|---|
| One for the whole organization | Finance |
| One for each account | Its team |
| Single services, such as data transfer | If they have surprised you before |
| Coverage and utilization of Savings Plans | To see unused commitments |

Set the amount a little above the normal month. If it warns every month, nobody reads it any more.

## Why did the warning come late?

- The data is updated up to three times a day, and costs often appear hours after the use.
- A forecast needs some weeks of data. New accounts don't have one.
- Each warning is sent once in the period, not every day.

For sudden jumps, also use [anomaly detection](../cost-anomaly-detection/index.md).

## Actions

A budget can do something by itself: attach an IAM policy or SCP that forbids new resources, or stop certain EC2 and RDS servers.

!!! warning "Only for test accounts"
    In production, an automatic stop costs more than the servers. Choose *approval by a person* there.

An action only stops what you name. Everything else continues to run and cost money.

## No message?

1. Is the address right, and isn't the email in the spam folder?
2. With SNS: does the topic allow `budgets.amazonaws.com`, and is the subscription confirmed?
3. Does the filter match? A tag only works after it was [turned on for costs](../cost-allocation-tags/index.md).
4. Do credits hide the costs? Exclude credits in the budget.

## Sources

- [AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)
- [Good practice](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html)
- [Actions](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-controls.html)

## See also

- [Cost Explorer](../cost-explorer/index.md)
- [Account structure](../../governance/account-structure/index.md)
