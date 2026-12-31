---
tags:
  - aws
  - certifications
description: "AWS certification review plan: six weeks to Solutions Architect Associate SAA-C03, with free material and practice exams."
---
# AWS Certification Review Plan

<div class="kb-summary">
Six weeks to the exam Solutions Architect Associate (SAA-C03).

*Applies to: AWS certifications, checked on 2026-12-31*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
g: "1. Read the\nexam guide"
l: "2. Learn one\ndomain per week"
h: "3. Try it\nin a test account"
p: "4. Practice exam"
w: "5. Study only\nwhat was wrong"
b: "6. Book"
g -> l -> h -> p -> w
w -> p: "below 80%"
w -> b: "80% or more"
```

## Six weeks

| Week | Learn | You can explain |
|---|---|---|
| 1 | Secure (30% of the exam): IAM, KMS, VPC, WAF | Why a request is allowed or denied |
| 2 | Resilient (26%): Multi-AZ, Auto Scaling, Route 53, SQS | What happens when one zone fails |
| 3 | Fast (24%): EC2 types, databases, caches, CloudFront | Which database fits which data |
| 4 | Cheap (20%): Savings Plans, Spot, S3 classes | The cheapest answer that still meets the need |
| 5 | Two full practice exams with a clock | Why each wrong answer is wrong |
| 6 | Weak topics only, then a last practice exam | Your three weakest topics |

## Material

| What | Price |
|---|---|
| [Exam guide](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html) | Free |
| AWS Skill Builder: courses and official practice questions | Partly free, more with a subscription |
| [Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html) | Free |
| [Disaster recovery on AWS](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-workloads-on-aws.html): the four strategies | Free |
| [AWS Workshops](https://workshops.aws/) | Free, but the services that you start can cost money |
| Tutorials Dojo, or the courses by Stephane Maarek on Udemy | Paid |

**Stay away from sites with "real exam questions".** Many answers there are wrong, and AWS can take your certificate away.

## A test account without surprises

New accounts get 100 dollars of credits, and up to 100 more for small tasks. The free plan ends after six months or when the credits are used up. The old "12 months free" is only for accounts from before July 15, 2025.

1. Turn on MFA for the root user.
2. Set a [budget](../../../cloud/aws/cost/budgets/index.md) of a few dollars with an alert.
3. Delete everything after each exercise. NAT gateways, load balancers and public IPv4 addresses cost money even when idle.

Sources: [exam guide](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html), [Free Tier](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier.html).
