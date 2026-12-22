---
tags:
  - aws
description: "AWS Savings Plans: the four types, how much to commit, coverage and utilization, typical mistakes, and how to return a plan."
---
# AWS Savings Plans

<div class="kb-summary">
With a Savings Plan, you promise to spend a certain amount per hour for one or three years, and pay less. You pay the amount even if you use nothing. So commit only to what runs day and night.

*Applies to: AWS Savings Plans · AWS CLI v2*
</div>

```d2
direction: right

u: "Usage in one hour"
p: "Savings Plan\n10 dollars per hour"
c: "Covered part\nlower price"
r: "Rest\nnormal price"
w: "Not used?\nYou pay anyway"

u -> p
p -> c
u -> r: "above 10 dollars"
p -> w: "below 10 dollars" {style.stroke-dash: 4}
```

## Types

| Type | Saves up to | Works for |
|---|---|---|
| **Compute** | 66 % | EC2 of every type and Region, Fargate, Lambda |
| EC2 Instance | 72 % | One family in one Region, such as `m7i` in Ireland |
| Database | 35 % | Aurora, RDS, DynamoDB, ElastiCache, OpenSearch and others. Only newer server generations |
| SageMaker AI | See price list | SageMaker AI |

Start with **Compute**. You save a little less, but you can change the server type, the Region, or move to containers.

## How much?

1. First delete what isn't needed, and choose the right sizes. Compute Optimizer helps.
2. Look at the lowest usage in the last 30 to 60 days, not at the average.
3. Look at the suggestion:

    ```bash
    aws ce get-savings-plans-purchase-recommendation --savings-plans-type COMPUTE_SP \
      --term-in-years ONE_YEAR --payment-option NO_UPFRONT --lookback-period-in-days SIXTY_DAYS \
      --query 'SavingsPlansPurchaseRecommendation.SavingsPlansPurchaseRecommendationSummary'
    ```

4. Buy 60 to 70 % of that, and more later. Several small plans that end at different times are safer than one large plan.

The suggestion doesn't know your plans. Will you turn something off or move it in the next year?

## Check every month

| Number | Question | Good |
|---|---|---|
| **Utilization** | How much of the promise do we use? | Close to 100 % |
| **Coverage** | How much of our usage has the lower price? | 70 to 80 % |

```bash
aws ce get-savings-plans-utilization --time-period Start=2026-11-01,End=2026-12-01 --query 'Total.Utilization'
aws savingsplans describe-savings-plans --states active --query 'savingsPlans[].[savingsPlanType,commitment,end]' --output table
```

Low utilization means that you pay for nothing. Low coverage means that you could save more.

## Good to know

- A plan **can't be canceled**. A plan with a promise of up to 100 dollars per hour can be returned within 7 days, if it's still the same calendar month.
- It doesn't renew by itself. Set a reminder for the end date, or put a new one in the queue. Otherwise the costs jump on this day.
- It doesn't reserve servers. If you must be sure to get capacity, add an *On-Demand Capacity Reservation*.
- It only lowers the price of the server. Windows licenses, disks and traffic aren't always included.
- Buy in the management account. Then it works for all accounts.

## Sources

- [Types](https://docs.aws.amazon.com/savingsplans/latest/userguide/plan-types.html)
- [Compared with Reserved Instances](https://docs.aws.amazon.com/savingsplans/latest/userguide/sp-ris.html)
- [Return a plan](https://docs.aws.amazon.com/savingsplans/latest/userguide/return-sp.html)

## See also

- [Reserved Instances](../reserved-instances/index.md)
- [Cost Explorer](../cost-explorer/index.md)
