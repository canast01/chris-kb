---
tags:
  - aws
description: "AWS Reserved Instances: when they still make sense, standard or convertible, databases, unused reservations, and what happens at the end."
---
# AWS Reserved Instances

<div class="kb-summary">
A Reserved Instance is a discount for a certain server type, not a real server. For EC2, Savings Plans are usually better. For databases, compare both, because a reservation can save more.

*Applies to: Amazon EC2 · Amazon RDS · AWS CLI v2*
</div>

```d2
direction: down

q: "What runs all the time?"
e: "EC2, Fargate, Lambda"
d: "Database, cache"
s: "Savings Plan"
c: "Will the type or engine\nchange in this time?"
db: "Database Savings Plan"
ri: "Reserved Instance"

q -> e -> s
q -> d -> c
c -> db: "maybe"
c -> ri: "no"
```

## Compared

| | Reserved Instance | Savings Plan |
|---|---|---|
| You promise | A certain type in a Region | An amount per hour |
| Another family | Only *convertible*, by an exchange | By itself with Compute |
| Fargate, Lambda | No | Yes |
| Reserves capacity | Only with a certain **zone** | No |
| Can be sold | EC2 *standard*, with limits | No |

## EC2: two classes

| Class | Saves up to | Change |
|---|---|---|
| Standard | 72 % | Only zone and size within the family (Linux) |
| Convertible | 66 % | Exchange for another type of the same or higher value |

For Linux with shared hardware, a regional reservation also works for other sizes of the family: one `m7i.xlarge` covers two `m7i.large`.

## Databases

RDS, ElastiCache, OpenSearch and Redshift have their own reservations. A reservation is only for **one** engine and one family. Check before you buy:

- Will the engine or the family stay the same for one or three years?
- Multi-AZ needs twice as much.
- Storage and backups aren't included.

```bash
aws rds describe-reserved-db-instances \
  --query 'ReservedDBInstances[].[DBInstanceClass,ProductDescription,DBInstanceCount,MultiAZ,State,StartTime,Duration]' --output table
```

## Is a reservation unused?

```bash
aws ce get-reservation-utilization --time-period Start=2026-11-01,End=2026-12-01 \
  --group-by Type=DIMENSION,Key=SUBSCRIPTION_ID \
  --query 'UtilizationsByTime[].Groups[].[Attributes.instanceType,Utilization.UtilizationPercentage,Utilization.UnusedHours]' --output table
aws ec2 describe-reserved-instances --filters Name=state,Values=active \
  --query 'ReservedInstances[].[InstanceType,InstanceCount,Scope,ProductDescription,End]' --output table
```

Common reasons:

- The servers got a new type.
- Another operating system: Linux, Windows and Red Hat are different.
- It's tied to a zone (*Availability Zone*), and the servers run in another one. For EC2, you can change it to the whole Region.
- Sharing between the accounts is turned off.

## The end

A reservation ends quietly. The server keeps running, but at the normal price from this hour on. Set a warning in Cost Explorer (*Reservations > Overview*) 60 days before, and then decide: a Savings Plan, a new reservation or nothing.

## Sources

- [Reserved Instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-reserved-instances.html)
- [Reservations for RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithReservedDBInstances.html)
- [Savings Plan or Reserved Instance?](https://repost.aws/knowledge-center/ec2-savings-plan-reserved-instances)

## See also

- [Savings Plans](../savings-plans/index.md)
- [Budgets](../budgets/index.md)
