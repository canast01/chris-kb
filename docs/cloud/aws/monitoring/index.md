---
tags:
  - aws
description: "AWS monitoring in plain words: which service answers which question, and the first alarms that every account needs."
---
# AWS Monitoring

<div class="kb-summary">
Start with the question. Is it slow? CloudWatch. Who changed it? CloudTrail. Is it AWS itself? AWS Health.

*Applies to: Amazon CloudWatch · AWS CloudTrail · AWS Health · Amazon EventBridge*
</div>

```d2
direction: right

r: "Servers and services"
m: "CloudWatch metrics"
l: "CloudWatch Logs"
t: "CloudTrail\nwho did what"
h: "AWS Health\nproblems at AWS"
a: "Alarms"
e: "EventBridge"
n: "Email, chat, ticket"

r -> m -> a -> n
r -> l -> a
t -> e -> n
h -> e
```

## Where do I look?

| Question | Service |
|---|---|
| CPU, memory, disk, errors, response time | [CloudWatch](cloudwatch/index.md) |
| What does the application say? | [CloudWatch Logs](cloudwatch-logs/index.md) |
| Who deleted or changed it? | [CloudTrail](cloudtrail/index.md) |
| How did the settings look before? | [AWS Config](../governance/aws-config/index.md) |
| Is there a problem or maintenance at AWS? | [AWS Health](aws-health/index.md) |
| Who talked to whom in the network? | [VPC Flow Logs](../networking/vpc-flow-logs/index.md) |

## The first alarms

1. Is the application reachable for users?
2. Servers: status check failed, disk almost full, memory
3. Load balancer: errors and unhealthy servers
4. Database: free storage, connections, CPU
5. Backup jobs that failed
6. Login of the root user
7. A [budget](../cost/budgets/index.md) that's used up too early

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="cloudwatch/"><strong>CloudWatch</strong><span>Metrics, dashboards and the agent.</span></a>
<a class="kb-card" href="cloudwatch-alarms/"><strong>CloudWatch alarms</strong><span>Alarms that people take seriously.</span></a>
<a class="kb-card" href="cloudwatch-logs/"><strong>CloudWatch Logs</strong><span>Search logs and lower the costs.</span></a>
<a class="kb-card" href="cloudtrail/"><strong>CloudTrail</strong><span>Who did what, and when?</span></a>
<a class="kb-card" href="eventbridge/"><strong>EventBridge</strong><span>React to events automatically.</span></a>
<a class="kb-card" href="aws-health/"><strong>AWS Health</strong><span>Outages and planned maintenance.</span></a>
</div>
