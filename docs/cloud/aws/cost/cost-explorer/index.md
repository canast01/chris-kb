---
tags:
  - aws
description: "AWS Cost Explorer: find out why the bill went up in five steps, which cost view to use, and the same questions from the command line."
---
# AWS Cost Explorer

<div class="kb-summary">
Cost Explorer shows what you paid, for which service, in which account and on which day. To find a cause, group by service first, and then by usage type.

*Applies to: AWS Cost Explorer · AWS CLI v2*
</div>

```d2
direction: right

a: "Costs are higher"
d: "By day:\nsince when?"
s: "By service:\nwhat?"
c: "By account and Region:\nwhere?"
u: "By usage type:\nwhy exactly?"
t: "CloudTrail:\nwho?"

a -> d -> s -> c -> u -> t
```

## Why did it go up?

1. Set *Granularity* to **Daily**, for the last 30 days. Is it a jump, a slow rise, or a single day?
2. Group by **Service**.
3. Filter this service, and group by **Linked account**, then by **Region**.
4. Group by **Usage type**. This shows the real reason:

| Usage type contains | Meaning |
|---|---|
| `BoxUsage` | EC2 servers, on demand |
| `EBS:VolumeUsage`, `EBS:SnapshotUsage` | Disks, snapshots |
| `NatGateway-Bytes` | Traffic through NAT |
| `DataTransfer-Out-Bytes` | Traffic to the internet |
| `DataTransfer-Regional-Bytes` | Traffic between zones |
| `DataProcessing-Bytes` | Logs that were written |
| `TimedStorage` | Storage in S3 or logs |

5. Look in [CloudTrail](../../monitoring/cloudtrail/index.md) at who created something on this day.

## Which view of the costs?

| View | Shows | Use |
|---|---|---|
| Unblended | What was charged on that day | Default, same as the bill |
| **Amortized** | Prepayments spread over the time | Comparing months, with Savings Plans |
| Net | After discounts | With special contracts |

If a month has a strange peak on the first day, it's often a prepayment or the monthly fees. Then look at *amortized*.

## On the command line

```bash
aws ce get-cost-and-usage --time-period Start=2026-11-01,End=2026-12-01 --granularity MONTHLY \
  --metrics UnblendedCost --group-by Type=DIMENSION,Key=SERVICE \
  --query 'ResultsByTime[].Groups[].[Keys[0],Metrics.UnblendedCost.Amount]' --output text | sort -t$'\t' -k2 -rn | head
```

The end date isn't included. Each call of this API costs one cent, so don't call it in a loop. The console is free.

## Good to know

- Data is up to 24 hours old. The current month changes until the bill is final.
- Costs of a single resource are only shown for the last 14 days, and only after you turn it on in the settings.
- For every detail over a long time, use **Data Exports** (Cost and Usage Report) to S3, and search it with Athena.
- Credits can hide the real costs. Exclude the *charge type* "Credit" to see them.

## Every month

Compare with the month before, write down the three largest changes with a reason, and give each one to an owner.

## Sources

- [Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html)
- [Data Exports](https://docs.aws.amazon.com/cur/latest/userguide/what-is-data-exports.html)

## See also

- [Cost allocation tags](../cost-allocation-tags/index.md)
- [Anomaly detection](../cost-anomaly-detection/index.md)
