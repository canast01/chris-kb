---
tags:
  - aws
  - troubleshooting
search:
  boost: 1.5
description: "AWS Support: the plans that change on January 1, 2027, choose the severity, what to put in the case, and get an answer faster."
---
# AWS: Open a Support Case

<div class="kb-summary">
**Three support plans end on January 1, 2027**: Developer, Business and Enterprise On-Ramp. Check your plan now. Without a paid plan, AWS doesn't answer technical questions.

*Applies to: AWS Support*
</div>

```d2
direction: right

h: "AWS Health\nknown problem?"
d: "Collect data\nIDs, times, messages"
c: "Open the case\nin the right account"
p: "Chat or phone\nif it's urgent"
u: "Answer questions\nquickly"

h -> d -> c -> p -> u
```

## Before you begin

- The case has to be opened **in the account that has the problem**.
- Your role needs the policy `AWSSupportAccess`. Test this before an emergency.
- Look at [AWS Health](../../monitoring/aws-health/index.md) first. If AWS already works on it, a case doesn't make it faster.

## Plans and answer times

| Situation | Business Support+ | Enterprise | Unified Operations |
|---|---|---|---|
| System that's critical for the business is down | 30 minutes | 15 minutes | 5 minutes |
| Production is down | 1 hour | 1 hour | 1 hour |
| Production has problems | 4 hours | 4 hours | 4 hours |
| System has problems | 12 hours | 12 hours | 12 hours |
| Question | 24 hours | 24 hours | 24 hours |

These are the times to the **first answer**, not to the solution.

If you have one of the old plans:

| Old plan | What happens |
|---|---|
| Developer, Business | They end on January 1, 2027. Change to Business Support+, which starts at 29 dollars per month and account |
| Enterprise On-Ramp | AWS moves you to Enterprise by itself, and tells you one month before |

The old plans stay in AWS GovCloud (US). Change the plan in the management account.

## Severity

Choose it honestly, by the effect on your business. If it gets worse, raise the severity in the case. For the two highest levels, somebody has to be reachable all the time.

## What to write

```text
What happens:    <exact message, with RequestId>
Since when:      <time in UTC>
Resources:       <IDs or ARNs, Region>
Effect:          <who can't work, how many>
How often:       <always, or about 1 of 20>
Works elsewhere: <other zone, other server>
Changed before:  <deployment, settings, nothing>
Already checked: <what, with the result>
Question:        <what you need from AWS>
```

One case for one problem. A precise time in UTC helps the most.

## Data that helps

| Problem | Send |
|---|---|
| Server | Instance ID, console output, result of the two status checks |
| Network | Both addresses, port, flow logs, `mtr` in **both** directions |
| S3 | `x-amz-request-id` and `x-amz-id-2` from the answer |
| Load balancer | ARN, some lines of the access log |
| RDS | Name, time, events, slow queries |
| EKS | Cluster ARN, output of `kubectl describe` |
| API | `RequestId`, and the output with `--debug`, **without** the lines with `Authorization` |

!!! danger "No passwords or keys in a case"
    Check each file before you upload it. Debug output, state files of Terraform and environment variables often contain secrets. AWS Support never needs your password or secret key. If something was sent by mistake, change it at once.

## Faster help

- For urgent cases, choose **chat or phone**, not the web form.
- Ask in the case for a transfer to a specialist of the service.
- With Enterprise, call your Technical Account Manager.
- No answer in time? Write into the same case, and don't open a second one.
- A quota isn't a technical problem. Use Service Quotas.
- Attack or stolen key? Write this in the first line, and see [If you were attacked](../../security/index.md#if-you-were-attacked). A question about the account or the bill is possible without a paid plan.

## Meanwhile

- Don't delete the server or database that has the problem. It's the evidence.
- Create a snapshot.
- Can you move to another zone, or [restore](../../backup/index.md) next to it?

## Verify resolution

- The action works again for users.
- You know the cause, or you have asked AWS for it in the case.
- The case is closed, and the number is in your ticket.

## Sources

- [Compare plans](https://aws.amazon.com/premiumsupport/plans/)
- [End of the old plans](https://docs.aws.amazon.com/awssupport/latest/user/aws-support-plans.html)
- [Cases](https://docs.aws.amazon.com/awssupport/latest/user/case-management.html)

## See also

- [Diagnostics](../diagnostics/index.md)
- [AWS Health](../../monitoring/aws-health/index.md)
