---
tags:
  - aws
description: "AWS costs in plain words: see them, get warned, assign them to teams, and save money in the right order."
---
# AWS Cost

<div class="kb-summary">
First turn off what nobody needs, then choose the right size, and only then commit for one or three years. In the other order, you commit to waste.

*Applies to: AWS Billing and Cost Management*
</div>

```d2
direction: right

s: "1. See\nCost Explorer, tags"
w: "2. Get warned\nbudgets, anomalies"
c: "3. Clean up\nunused things"
r: "4. Right size"
p: "5. Commit\nSavings Plans"

s -> w -> c -> r -> p
p -> s: "every month"
```

## Find waste quickly

| Look for | Command |
|---|---|
| Volumes without a server | `aws ec2 describe-volumes --filters Name=status,Values=available --query 'Volumes[].[VolumeId,Size,CreateTime]' --output table` |
| Unused public addresses | `aws ec2 describe-addresses --query 'Addresses[?AssociationId==null].PublicIp'` |
| Servers that were stopped long ago | `aws ec2 describe-instances --filters Name=instance-state-name,Values=stopped --query 'Reservations[].Instances[].[InstanceId,StateTransitionReason]' --output table` |
| Logs that are kept forever | See [CloudWatch Logs](../monitoring/cloudwatch-logs/index.md#set-a-retention-time) |
| Expensive traffic through NAT | See [NAT gateway](../networking/nat-gateway/index.md#costs) |
| Suggestions by AWS | **Cost Optimization Hub** and Compute Optimizer in the console |

Test systems that only run on working days from 7 to 19 o'clock cost about a third.

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="cost-explorer/"><strong>Cost Explorer</strong><span>Why was the bill higher?</span></a>
<a class="kb-card" href="cost-explorer-billing/"><strong>Billing</strong><span>Bills, payments and who sees them.</span></a>
<a class="kb-card" href="budgets/"><strong>Budgets</strong><span>A warning before it's too late.</span></a>
<a class="kb-card" href="cost-anomaly-detection/"><strong>Anomaly detection</strong><span>Notice unusual costs.</span></a>
<a class="kb-card" href="cost-allocation-tags/"><strong>Cost allocation tags</strong><span>Which team pays?</span></a>
<a class="kb-card" href="savings-plans/"><strong>Savings Plans</strong><span>Commit and save up to 72 %.</span></a>
<a class="kb-card" href="reserved-instances/"><strong>Reserved Instances</strong><span>For databases and existing contracts.</span></a>
</div>
