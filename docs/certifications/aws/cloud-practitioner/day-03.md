---
tags:
  - aws
  - certifications
description: "AWS CLF-C02 day 3: EC2 types and prices, Auto Scaling, load balancers, Lambda and containers, with 50 questions."
---
# CLF-C02 Day 3 — Compute

<div class="kb-summary">
EC2 and how to pay for it, load balancers, Lambda and containers.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## Learn First

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "How will it run?" {shape: diamond}
e: "EC2\na server you manage"
c: "ECS or EKS\ncontainers"
l: "Lambda\na piece of code"
q -> e: "full control"
q -> c: "containers"
q -> l: "short jobs"
```

**How to pay for EC2: the exam asks this often**

| Option | Discount | Best for |
|---|---|---|
| On-Demand | None | Short tests, unknown use |
| Reserved | Up to 72%, for 1 or 3 years | Steady use |
| Savings Plans | Up to 72%, for 1 or 3 years | Steady use, but flexible. Also Lambda and Fargate |
| Spot | Up to 90% | Jobs that may stop after a 2-minute warning. Never databases |
| Dedicated Host | | Licenses tied to a physical server |

**Instance types**

| Type | Examples | For |
|---|---|---|
| General purpose | T, M | Most things |
| Compute | C | Calculations, games |
| Memory | R, X | Big databases in memory |
| Storage | I, D | Very many reads and writes |
| Accelerated | P, G | Graphics, AI |

**The others**

- **Auto Scaling:** adds and removes servers by need
- **Load balancers:** ALB for web (layer 7), NLB for TCP/UDP (layer 4), GLB for firewalls
- **Lambda:** runs up to 15 minutes, you pay per run
- **Elastic Beanstalk:** you upload code, AWS does the rest
- **ECS, EKS:** containers, EKS with Kubernetes. **Fargate:** runs them without servers for you to manage
- **Lightsail:** a simple server with a fixed price

## Abbreviations

??? note "Open the list"

    | Acronym | Definition |
    |---|---|
    | `EC2` | Elastic Compute Cloud (virtual servers) |
    | `AMI` | Amazon Machine Image (OS template for EC2) |
    | `EBS` | Elastic Block Store (block storage for EC2) |
    | `ELB` | Elastic Load Balancer |
    | `ALB` | Application Load Balancer (HTTP/HTTPS, Layer 7) |
    | `NLB` | Network Load Balancer (TCP/UDP, Layer 4) |
    | `GLB` | Gateway Load Balancer (third-party appliances) |
    | `ASG` | Auto Scaling Group |
    | `vCPU` | Virtual CPU (portion of physical CPU core) |
    | `GPU` | Graphics Processing Unit (for ML/graphics) |
    | `HPC` | High Performance Computing |
    | `BYOL` | Bring Your Own License |
    | `CI/CD` | Continuous Integration / Continuous Delivery |
    | `K8s` | Kubernetes (container orchestration, 8 letters between K and s) |

## 50 Questions

Answer first, then tap the question to check.

??? question "Q1. What is Amazon EC2?"

    Elastic Compute Cloud — virtual servers in the cloud. Like a VM on your VMware cluster but AWS owns the hardware.

    - **YOU manage:** OS, apps, data, security groups.
    - **AWS manages:** physical servers, hypervisor, network hardware.

??? question "Q2. EC2 family for in-memory databases like SAP HANA?"

    Memory Optimized (R5, X1 family).

    - **SAP HANA:** SAP's enterprise database that keeps data in RAM.

    RAM is 1,000x faster than SSD — memory-optimized maximizes this.

??? question "Q3. EC2 family for machine learning with GPUs?"

    Accelerated Computing (P3, G4 family).

    - **GPU:** Graphics Processing Unit: thousands of small cores for parallel math — perfect for ML/AI matrix operations.

??? question "Q4. Which EC2 option has no upfront commitment and highest hourly cost?"

    On-Demand Instances. Maximum flexibility, maximum per-hour price.

    - **Best for:** testing, unknown workloads, short-term experiments.

??? question "Q5. Which EC2 option offers up to 90% discount but can be interrupted?"

    Spot Instances. AWS needs capacity back → 2-min warning → terminated.

    - **Good:** batch jobs, big data, CI/CD, rendering (can restart).
    - **Bad:** production databases, real-time apps (cannot interrupt).

??? question "Q6. When would you NOT use Spot Instances?"

    - **Critical workloads that cannot be interrupted:** databases, real-time apps. If Spot is terminated at 11 PM → production DOWN.

??? question "Q7. Best option for steady-state workload running 24/7 for 3 years?"

    Reserved Instances — 3-year commitment = up to 72% savings.

    - **3yr m5.xlarge:** $5,046 On-Demand vs about $1,413 Reserved = 72% off.

??? question "Q8. Difference between Standard and Convertible Reserved Instances?"

    - **Standard RI:** biggest discount (72%), cannot change instance type.
    - **Convertible RI:** smaller discount (about 66%), CAN change instance family.

??? question "Q9. Company needs dedicated physical servers for software licensing."

    Dedicated Hosts. BYOL = Bring Your Own License. You see exact socket/core count for Oracle/Windows licensing.

??? question "Q10. Difference between Dedicated Hosts and Dedicated Instances?"

    - **Dedicated Host:** you control and see the physical server.
    - **Dedicated Instance:** dedicated hardware but AWS manages the host.

??? question "Q11. What is Auto Scaling?"

    Automatically adjusts EC2 instance count based on demand. Scale out (add instances) when demand rises. Scale in (remove instances) when demand drops.

    Example: at least 2 servers, at most 10.

    - **Processor above 70%:** start more
    - **Processor below 30%:** stop some

??? question "Q12. Difference between scaling out and scaling up?"

    - **Scale OUT (horizontal):** add more instances. No downtime. Preferred.
    - **Scale UP (vertical):** increase size of existing instance. Requires restart.

??? question "Q13. Which ELB operates at Layer 7 and supports HTTP/HTTPS routing?"

    Application Load Balancer (ALB).

    - **Layer 7:** Application layer. Can route by URL path, hostname, headers.
    - **Example:** /api/\* → Server Group A, /web/\* → Server Group B

??? question "Q14. Which ELB for ultra-low latency TCP/UDP traffic?"

    Network Load Balancer (NLB).

    - **Layer 4:** Transport layer. Handles millions of requests/second.
    - **Use for:** gaming (UDP), financial trading (TCP), IoT.

??? question "Q15. What is AWS Lambda?"

    Serverless compute — run code without managing servers.

    - **Event-driven:** triggers from S3, API Gateway, SQS, CloudWatch, etc.

    Pay ONLY when code runs. Free tier: 1M requests/month forever.

??? question "Q16. Maximum execution time for a Lambda function?"

    15 minutes (900 seconds). If > 15 min needed: use EC2 or ECS.

??? question "Q17. How are you charged for Lambda?"

    Number of requests + duration of execution. Pay $0 when not running. 3 AM with no requests = $0 cost.

??? question "Q18. What is Elastic Beanstalk?"

    PaaS — deploy your application, AWS handles everything else. Upload code → Beanstalk creates EC2, ELB, ASG, security groups.

    - **Supported:** Java, .NET, PHP, Python, Ruby, Go, Node.js, Docker.

??? question "Q19. Compute service for Docker containers without managing servers?"

    AWS Fargate — serverless containers. No EC2 instances to manage.

    - **Docker:** platform for building/running containers.
    - **Container:** lightweight VM-like unit packaging app and dependencies.

??? question "Q20. Difference between ECS and EKS?"

    - **ECS:** AWS's own container orchestration (simpler, AWS-native).
    - **EKS:** Managed Kubernetes on AWS (for teams already using K8s).
    - **K8s:** Kubernetes (industry standard container orchestration).

??? question "Q21. Startup wants to deploy web app without managing any servers?"

    Lambda (backend functions) + Elastic Beanstalk (full app deployment). Fargate also valid for containerized apps.

    - **REST API:** Representational State Transfer API (web standard).

??? question "Q22. Which option commits to $/hr across EC2, Lambda, and Fargate?"

    Savings Plans — more flexible than Reserved Instances.

    - **Compute Savings Plans:** apply across EC2, Lambda, Fargate.
    - **EC2 Instance Savings Plans:** specific family/region, higher discount.

??? question "Q23. Batch processing jobs that can be interrupted. Best option?"

    Spot Instances — up to 90% savings, batch jobs can restart.

??? question "Q24. What happens to Spot Instance when AWS needs capacity back?"

    2-minute warning, then terminated. Unsaved data = LOST. Save checkpoints to S3 regularly for restartable jobs.

??? question "Q25. Which load balancer for third-party virtual firewall appliances?"

    Gateway Load Balancer (GWLB/GLB). Intercepts all traffic, routes through Palo Alto/Fortinet, returns.

??? question "Q26. Two services that handle traffic spikes automatically?"

    Auto Scaling (adjusts instance count) + Elastic Load Balancing (distributes traffic to healthy instances).

??? question "Q27. Best EC2 family for a web server with balanced requirements?"

    General Purpose (T3, M5 family).

    - **Memory trick:** M5 = "Medium/balanced", C5 = "CPU", R5 = "RAM".

??? question "Q28. What is an EC2 instance profile?"

    Container that passes an IAM Role to an EC2 instance so it can make AWS API calls. App retrieves temp credentials automatically from http://169.254.169.254 (instance metadata service).

??? question "Q29. Company wants Java web app deployed without managing EC2?"

    AWS Elastic Beanstalk — supports Java (WAR files) and manages all underlying infrastructure automatically.

    - **JDK:** Java Development Kit. WAR = Web Application Archive.

??? question "Q30. How does serverless differ from traditional compute?"

    - **Serverless:** don't provision, manage, or pay for idle servers.

    Pay only when code actually runs. Lambda, Fargate, DynamoDB, S3.

??? question "Q31. Which is correct about Reserved Instances? A) Change types freely B) 1 or 3 year commitment C) More expensive than On-Demand D) One region only"

    B — RI requires 1 or 3 year commitment.

??? question "Q32. HPC simulations. Which EC2 family?"

    Compute Optimized (C5/C5n for CPU) or Accelerated (P3/P4 for GPU).

    - **HPC:** High Performance Computing (scientific simulations).
    - **EFA:** Elastic Fabric Adapter (low-latency HPC networking).

??? question "Q33. Relationship between ECS and Fargate?"

    Fargate is a LAUNCH TYPE for ECS (and EKS) that removes need to manage underlying EC2 infrastructure for containers.

??? question "Q34. Which service automatically replaces unhealthy EC2 instances?"

    Auto Scaling — health checks detect failure, terminate, replace. Self-healing infrastructure with no human intervention needed.

??? question "Q35. Media company processes video in 6-hour nightly batch jobs?"

    Spot Instances — batch jobs can tolerate interruption, 90% savings.

??? question "Q36. Benefit of multiple AZs with Application Load Balancer?"

    High availability — if one AZ fails, ELB routes to healthy AZs. ALB automatically discovers new instances added by Auto Scaling.

??? question "Q37. Best option for a 3-day experiment?"

    On-Demand — no commitment, pay hourly, stop when done.

??? question "Q38. Which is a valid Lambda trigger? A) S3 object upload B) DynamoDB change C) EC2 launch D) All of the above"

    D — Lambda can be triggered by hundreds of AWS events.

??? question "Q39. What type of scaling does a load balancer support?"

    Horizontal scaling (scale out) — distributing traffic across multiple instances instead of one large server.

??? question "Q40. Migrate VMware workloads to AWS. Which service?"

    Amazon EVS (Elastic VMware Service) — VMware Cloud Foundation in your own VPC. vMotion/HCX for live VM migration with no application changes. VMware Cloud on AWS also still exists, but Broadcom sells and runs it.

    - **HCX:** Hybrid Cloud Extension (VMware migration tool).

??? question "Q41. What does EC2 stand for?"

    Elastic Compute Cloud.

    - **Elastic:** scales on demand. Compute = CPU+RAM. Cloud = AWS hosted.

??? question "Q42. Which is NOT a valid EC2 purchasing option? A) On-Demand B) Spot C) Perpetual License D) Savings Plans"

    C — Perpetual License is not an EC2 pricing model.

??? question "Q43. How much can Reserved Instances save vs On-Demand?"

    Up to 72% with 3-year all-upfront commitment.

??? question "Q44. How much can Spot Instances save?"

    Up to 90% vs On-Demand pricing.

??? question "Q45. Compute Savings Plans vs EC2 Instance Savings Plans?"

    - **Compute SP:** applies to EC2+Lambda+Fargate, any region (66% off).
    - **EC2 Instance SP:** specific instance family in specific region (72% off).

??? question "Q46. Which service for a serverless REST API backend?"

    AWS Lambda with API Gateway — standard serverless API pattern.

??? question "Q47. Company wants to never over-provision compute. Which feature?"

    Auto Scaling — automatically adjusts capacity to match actual demand. Never paying for idle capacity. Never running short either.

??? question "Q48. What makes Fargate different from containers on EC2?"

    With Fargate you don't manage underlying EC2 instances at all. Just define container CPU/memory requirements, AWS handles the rest.

??? question "Q49. Which model for new app with completely unknown usage pattern?"

    On-Demand — no commitment. Observe actual usage for 3 months, then buy Reserved Instances or Savings Plans based on real data.

??? question "Q50. Financial company needs EC2 physically isolated from other customers?"

    Dedicated Hosts or Dedicated Instances — hardware not shared with other AWS customer accounts.

    - **Tenancy:** who shares physical hardware.

## Next

- [Day 4: Storage](day-04.md)
- [The whole plan](index.md)
