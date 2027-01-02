---
tags:
  - aws
  - certifications
description: "AWS CLF-C02 day 8: CloudFormation, Organizations, billing tools, support plans and the free tier, with 50 questions."
---
# CLF-C02 Day 8 — Management and Pricing

<div class="kb-summary">
Tools to manage AWS, what it costs, and the new support plans.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## Learn First

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
b: "Before: Pricing Calculator"
n: "Now: Budgets, warns you"
a: "After: Cost Explorer, charts"
b -> n -> a
```

| Tool | For |
|---|---|
| Pricing Calculator | What **will** it cost? |
| Budgets | Warn me when it costs too much |
| Cost Explorer | Charts of what it **did** cost, and a forecast |
| Cost and Usage Report | Every detail |
| Cost allocation tags | Which department? |
| Compute Optimizer | Is this server too big? |

**Three rules of AWS prices:** pay as you go, save when you commit, pay less when you use more. Data **into** AWS is free, data **out** costs money.

**Support plans: new since January 1, 2027**

| Plan | From | Fastest answer |
|---|---|---|
| Basic | Free | Only account and billing |
| Business Support+ | $29 a month for each account | 30 minutes |
| Enterprise | $5,000 a month | 15 minutes, with a personal contact (TAM) |
| Unified Operations | $50,000 a month | 5 minutes, with a TAM |

Old practice exams still show *Developer* and *Business*.

**Free tier:** accounts since July 15, 2025 get up to $200 in credits, for up to 6 months.

**Many accounts:** Organizations gives one bill, and limits with SCPs. An SCP **never gives** rights. Control Tower sets up many accounts with good rules.

**Build from a file:** CloudFormation. **With a programming language:** CDK. **Look after servers:** Systems Manager.

## Abbreviations

??? note "Open the list"

    | Acronym | Definition |
    |---|---|
    | `IaC` | Infrastructure as Code |
    | `CDK` | Cloud Development Kit (define infra in Python/Java/TypeScript) |
    | `TCO` | Total Cost of Ownership |
    | `TAM` | Technical Account Manager |
    | `CUR` | Cost and Usage Report (most detailed billing data) |
    | `OU` | Organizational Unit |
    | `SCP` | Service Control Policy |
    | `CapEx` | Capital Expenditure (upfront purchase) |
    | `OpEx` | Operational Expenditure (ongoing costs) |
    | `SSM` | Systems Manager |
    | `WAF` | Well-Architected Framework |

## 50 Questions

Answer first, then tap the question to check.

??? question "Q1. What is AWS CloudFormation?"

    Infrastructure as Code — define AWS resources in JSON or YAML templates. Deploy as a "stack" — create, update, delete all resources together.

    - **Same template + deploy 10 times:** same result every time.
    - **IaC:** Infrastructure as Code (treat infra like software — versioned, repeatable).

??? question "Q2. What is a CloudFormation Stack?"

    Collection of AWS resources created, updated, deleted as a unit. Template → Stack. Delete stack → all resources deleted automatically. Prevents orphaned resources (forgotten EC2s, security groups, etc.).

??? question "Q3. Benefit of CloudFormation over manually creating resources?"

    Repeatability, consistency, version control, disaster recovery (redeploy template).

    - **Config drift:** gradual deviation from intended configuration over time.

    CloudFormation Drift Detection finds resources changed outside CloudFormation.

??? question "Q4. Three fundamental AWS pricing principles?"

    1. Pay as you go (no upfront, variable costs).
    2. Save when you reserve (1-3 year commits = 72% off).
    3. Pay less as you use more (volume discounts).

??? question "Q5. Is data transfer INTO AWS charged?"

    NO — data transfer IN from the internet is FREE. Traffic between regions or AZs, and through a NAT gateway, can cost money.

??? question "Q6. Is data transfer OUT of AWS charged?"

    YES — outbound to internet about $0.09/GB.

    - **S3 → CloudFront:** FREE. CloudFront → users: cheaper than S3 direct.
    - **Cross-region:** about $0.02/GB. Same region/AZ via private IP: FREE.

??? question "Q7. What is the AWS Free Tier?"

    - **Always Free (permanent):** Lambda 1M req/month, DynamoDB 25GB, etc.
    - **New accounts (since July 15, 2025):** $100 credits + up to $100 more for small tasks.

    The free account plan ends after 6 months or when the credits are used up.

    - **Accounts from before that date:** old model with 12 months free (EC2 750 hrs, S3 5GB).

??? question "Q8. How many Lambda requests in always-free tier?"

    1 million requests/month FOREVER + 400,000 GB-seconds compute/month. Most small apps run on Lambda completely free permanently.

??? question "Q9. What is AWS Cost Explorer?"

    Visualize and analyze historical spending. RI recommendations. Forecasting. View by service, tag, region, account. FREE to use.

    - **Direction:** looking BACKWARD (and forecasting forward).

??? question "Q10. What is AWS Budgets?"

    Set spending/usage thresholds and receive alerts.

    - **Budget Actions:** automatically apply IAM or SCP policies when exceeded.
    - **Direction:** looking FORWARD (prevent overspend proactively).

??? question "Q11. Which tool provides most granular billing data?"

    AWS Cost and Usage Report (CUR) — hourly line-item detail. Delivered to S3. Query with Athena. Used for chargebacks/showbacks. Blended vs unblended cost. RI discounts applied per line item.

??? question "Q12. Which tool estimates costs BEFORE deploying?"

    AWS Pricing Calculator at calculator.aws. No AWS account needed. FREE.

    - **Build estimate:** add services → see monthly cost → share URL.

??? question "Q13. Which support plan has a dedicated TAM?"

    Enterprise Support ($5,000+/month) — dedicated TAM assigned to your account. Unified Operations ($50,000+/month) also has one. Business Support+: no TAM.

??? question "Q14. Which plan for 24/7 phone+chat with 1-hour prod-down response?"

    Business Support+ (from $29/month per account).

    - **Response times:** General guidance 24hr, System impaired 12hr, Prod impaired 4hr, Prod DOWN 1 HOUR, business-critical system down 30 MINUTES.

??? question "Q15. Startup needs AWS support but only $29/month budget?"

    Business Support+ — starts at $29/month per account, 24/7, also for production.

    - **Old answer:** Developer Support. AWS ends that plan on January 1, 2027.

??? question "Q16. What is AWS Organizations?"

    Central management of multiple AWS accounts. Consolidated billing (one invoice, volume discounts, RI sharing). Service Control Policies (SCPs) for account-level guardrails.

??? question "Q17. What is a Service Control Policy (SCP)?"

    Policy at organizational level setting MAXIMUM permission limits. SCPs can only RESTRICT, never GRANT permissions.

    - **Example:** DENY all services except in us-east-1 and us-west-2.

??? question "Q18. Can an SCP grant permissions to a user?"

    NO. SCPs only restrict. Actual permissions still need IAM policies.

    - **Effective permissions:** SCP (ceiling) AND IAM policies (grant).

    Must satisfy BOTH to get access.

??? question "Q19. Benefit of consolidated billing in Organizations?"

    One bill for all accounts. Volume discounts combined across accounts.

    - **RI sharing:** unused RI in Account A auto-applies to Account B.

    Save money by pooling usage for better discount tiers.

??? question "Q20. What is AWS Control Tower?"

    Sets up and governs a secure multi-account environment.

    - **Landing Zone:** pre-configured accounts (Management, Log Archive, Security).
    - **Guardrails:** SCPs + Config rules (Mandatory, Recommended, Elective).

??? question "Q21. Difference between CloudFormation and CDK?"

    - **CloudFormation:** templates in JSON or YAML (declarative).
    - **CDK:** define infra in Python/Java/TypeScript → generates CloudFormation.
    - **CDK benefits:** loops, functions, type checking, IDE autocomplete.

??? question "Q22. What is Systems Manager Session Manager?"

    Browser-based shell access to EC2 with NO SSH keys, NO port 22, NO bastion. All sessions logged in CloudTrail. Works for private instances via SSM agent.

??? question "Q23. What is Systems Manager Run Command?"

    Execute scripts/commands on many EC2 instances simultaneously.

    - **"Patch 500 web servers NOW":** one Run Command → done in minutes.

    Results per server. Rate control (e.g., 50 servers at a time).

??? question "Q24. What is Systems Manager Patch Manager?"

    Automate OS patching. Define patch baseline. Schedule maintenance windows. Auto-patches during window. Reports compliance status per instance.

??? question "Q25. What is AWS Service Catalog?"

    Create approved IT service catalog. Teams self-serve compliant resources. Admin creates product (approved EC2 with correct tags/encryption). Developer selects from catalog → compliance automatic.

??? question "Q26. Which tool for understanding and forecasting your AWS bill?"

    AWS Cost Explorer — charts of historical spending + cost forecast.

??? question "Q27. Company wants alert when monthly AWS bill exceeds $1,000?"

    AWS Budgets — set $1,000 cost budget with alert at 80% and 100%.

??? question "Q28. Difference between AWS Budgets and Cost Explorer?"

    - **Budgets:** proactive alerts and actions (FORWARD looking, prevent overspend).
    - **Cost Explorer:** analytical charts and history (BACKWARD looking, understand spend).

??? question "Q29. What does the EC2 free tier look like?"

    - **New accounts:** you pay with credits (up to $200), on small instance types.
    - **Accounts from before July 15, 2025:** 750 hours/month t2.micro or t3.micro for 12 months.
    - **750 hours:** 1 instance running 24/7. 2 instances = 1,460 hours, 710 are charged.

??? question "Q30. What happens when the free account plan ends?"

    It ends after 6 months or when the credits are used up. Upgrade to the paid plan to keep the account. Always-free offers (Lambda, DynamoDB) continue.

    - **Best practice:** set a $1 Budget alert.

??? question "Q31. Which plan for 15-minute critical response?"

    Enterprise Support ($5,000+/month) — 15-minute response for business-critical down.

    - **Unified Operations:** 5 minutes. Business Support+: 30 minutes.

??? question "Q32. What is a CloudFormation ChangeSet?"

    Preview of changes BEFORE executing update. Shows: + Add, ~ Modify, - Delete. Prevents accidental deletions (like production database). Review ChangeSet → fix issues → execute safely.

??? question "Q33. What is CloudFormation Drift Detection?"

    Detects when actual configuration differs from CloudFormation expected state. "Who manually changed that security group in the console?"

    - **Drift:** difference between actual state and IaC template.

??? question "Q34. Business Support+: response time when a production system is down?"

    1 HOUR for production system down, 30 MINUTES for business-critical system down.

    - **Response time:** when engineer contacts you (not fix time).

??? question "Q35. Basic plan customer has a critical production outage. What help do they get?"

    None for technical questions. Basic only covers account and billing help. Production needs at least Business Support+. (The Developer plan from old questions ends on January 1, 2027.)

??? question "Q36. What is AWS Compute Optimizer?"

    Analyzes CloudWatch metrics → recommends right-sized resources. "This m5.4xlarge runs at 2% CPU — downsize to m5.xlarge, save $280/month."

    - **Analyzes:** EC2 instances, EBS volumes, Lambda functions.

??? question "Q37. Which provides recommendations across Cost, Performance, Security, FT, Limits?"

    AWS Trusted Advisor.

??? question "Q38. Difference between Trusted Advisor and Cost Explorer?"

    - **Trusted Advisor:** "Here is what you should DO" (actionable recommendations).
    - **Cost Explorer:** "Here is how you SPENT money" (analytical visibility).

??? question "Q39. Which CloudFormation resource type for nested stack?"

    AWS::CloudFormation::Stack — modular template composition.

    - **Benefits:** reuse templates, teams own their templates, easier to manage large stacks.

??? question "Q40. What is the AWS Well-Architected Framework?"

    Best practices across 6 pillars.

    - **Memory:** "Only Stupid Rabbits Play Cost-free Sustainability" Operational Excellence, Security, Reliability, Performance, Cost, Sustainability.

??? question "Q41. 6th pillar of Well-Architected Framework added in 2021?"

    Sustainability — minimize environmental impact. Right-size resources, use managed services, maximize utilization.

    - **AWS:** 100% renewable energy (achieved 2023), water positive 2030, net zero 2040.

??? question "Q42. Give partner access without creating IAM users?"

    IAM Roles with cross-account trust policy. Partner assumes role → gets temporary credentials → accesses specific resources. Role can be revoked instantly. No permanent credentials shared.

??? question "Q43. Custom reports on spending by department, project, and time?"

    AWS Cost and Usage Report (CUR) + Amazon Athena. CUR delivers to S3 → Athena SQL queries for custom analysis.

??? question "Q44. What are AWS Cost Allocation Tags?"

    Key-value pairs on resources that appear in billing reports.

    - **Example:** Project=WebApp, Environment=Prod, Team=Backend, Owner=alice.

    Must activate tags in billing console for them to appear in reports.

??? question "Q45. How do you compare on-premises cost with AWS?"

    AWS Migration Evaluator builds a business case from your real usage. AWS Pricing Calculator estimates the AWS side. (The old TCO Calculator is gone.)

    - **On-premises hidden costs:** power, cooling, space, staff, hardware refresh.
    - **TCO:** Total Cost of Ownership (ALL costs over time).

??? question "Q46. How do Reserved Instances work with consolidated billing?"

    RI discounts shared across all accounts in Organizations. Unused RI in Account A auto-applies to Account B's matching instance. Can disable RI sharing per account if needed.

??? question "Q47. What is Amazon Managed Grafana?"

    Managed Grafana for visualizing CloudWatch, Prometheus, X-Ray data. Build operational dashboards. AWS manages server, you manage dashboards.

    - **Prometheus:** open-source monitoring time-series database.

??? question "Q48. Which monitors costs and can automatically restrict usage when exceeded?"

    AWS Budgets Actions — applies IAM policies or SCPs when budget exceeded.

    - **Example:** deny ec2:RunInstances for dev group when budget hit 90%.

??? question "Q49. AWS Free Tier for S3?"

    - **New accounts:** paid from the free tier credits (up to $200).
    - **Accounts from before July 15, 2025:** 5GB Standard, 20,000 GET and 2,000 PUT per month for 12 months.

??? question "Q50. Minimum plan for 24/7 phone and chat support?"

    Business Support+ (from $29/month per account).

    - **Basic:** no technical cases. In old practice exams the answer is "Business Support."

## Next

- [Day 9: Migration and Architecture](day-09.md)
- [The whole plan](index.md)
