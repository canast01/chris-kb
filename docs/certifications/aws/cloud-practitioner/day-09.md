---
tags:
  - aws
  - certifications
description: "AWS CLF-C02 day 9: the 7 Rs of migration, CAF, the Well-Architected pillars, SQS and SNS, with 50 questions."
---
# CLF-C02 Day 9 — Migration and Architecture

<div class="kb-summary">
The ways to move to the cloud, the two frameworks, and messages between programs.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## Learn First

**The 7 Rs of migration**

| R | What you do |
|---|---|
| Retire | Switch it off |
| Retain | Leave it where it is, for now |
| Rehost | Move it as it is (*lift and shift*) |
| Relocate | Move whole VMware systems |
| Repurchase | Buy a finished service (SaaS) |
| Replatform | Small improvements, such as to RDS |
| Refactor | Build it new for the cloud. Most work, most benefit |

**Well-Architected: 6 pillars**

| Pillar | Think of |
|---|---|
| Operational excellence | Automatic work, monitoring |
| Security | Least rights, encryption |
| Reliability | Comes back after a fault |
| Performance efficiency | The right size |
| Cost optimization | No waste |
| Sustainability | The environment |

**Cloud Adoption Framework (CAF): 6 views.** Business, People, Governance, Platform, Security, Operations.

**Messages between programs**

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "Program sends"
n: "SNS: to all at once"
q: "SQS: waits in line"
c: "Program fetches it\nwhen it has time"
p -> n -> q -> c
```

| Service | Remember |
|---|---|
| SNS | Sends to many, at once |
| SQS | Keeps messages up to 14 days. FIFO keeps the order |
| Kinesis | A steady stream of data |
| EventBridge | Something happened, so do this |
| Step Functions | Several steps in order |

**Moving tools:** MGN for servers, DMS for databases, DataSync for files.

## Abbreviations

??? note "Open the list"

    | Acronym | Definition |
    |---|---|
    | `CAF` | Cloud Adoption Framework (6 perspectives for cloud adoption) |
    | `MGN` | Application Migration Service (lift-and-shift tool) |
    | `FIFO` | First In First Out (queue ordering guarantee) |
    | `DLQ` | Dead Letter Queue (for failed message processing) |
    | `MQTT` | Message Queuing Telemetry Transport (IoT protocol) |
    | `CCoE` | Cloud Center of Excellence |
    | `PIR` | Post-Incident Review (also called post-mortem) |
    | `ROI` | Return on Investment |
    | `ITIL` | IT Infrastructure Library (IT service mgmt framework) |
    | `KPI` | Key Performance Indicator |
    | `ITSM` | IT Service Management |

## 50 Questions

Answer first, then tap the question to check.

??? question "Q1. What are the 7 R's of migration?"

    Rehost, Replatform, Repurchase, Refactor, Retire, Retain, Relocate.

    - **Memory for the first six:** "Real People Really Refuse Refactoring Regularly"

??? question "Q2. Which migration strategy is “lift and shift”?"

    Rehost — move to EC2 exactly as-is. No code or architecture changes.

    - **Tool:** AWS Application Migration Service (MGN). Continuous replication.

    Fastest to execute. Lowest effort. Least cloud benefit long-term.

??? question "Q3. Moving MySQL from EC2 to RDS with minimal changes. Which R?"

    Replatform — move to managed service with minor optimization.

    - **App code:** unchanged. Operations: better (AWS manages patching/backups).
    - **Other examples:** Tomcat on EC2 → Elastic Beanstalk, Redis on EC2 → ElastiCache.

??? question "Q4. Which R requires most effort but provides most cloud benefit?"

    Refactor (re-architect) — rebuild as cloud-native. Monolith → microservices, Lambda, containers, event-driven. Highest effort, highest ROI long-term. 50-70% cost savings possible.

??? question "Q5. Which R means shutting off applications no longer needed?"

    Retire — discover unused/redundant apps and decommission them.

    - **Typical:** 10-20% of enterprise applications can be retired at migration time.
    - **Reduces:** migration scope, ongoing costs, security attack surface.

??? question "Q6. Which R means keeping apps on-premises for now?"

    Retain — not ready, recently purchased hardware, compliance requirement, mainframe with no cloud equivalent, too complex to migrate now. Revisit retained apps periodically as cloud options evolve.

??? question "Q7. What are the 6 perspectives of the AWS CAF?"

    Business, People, Governance, Platform, Security, Operations.

    - **Memory trick:** "Business People Go Play Soccer Online"

??? question "Q8. Which CAF perspective focuses on HR and change management?"

    People perspective — culture change, skills development (certs!), organizational change management, leadership alignment.

??? question "Q9. What is AWS Migration Hub?"

    Central dashboard tracking migration status across all tools and accounts. It ends on March 31, 2027. AWS replaces it with AWS Transform.

??? question "Q10. What is AWS Application Migration Service (MGN)?"

    Continuous block-level replication from source servers to AWS.

    - **Steps:** Install agent → Continuous replication → Test launch → Cutover.
    - **Downtime:** minutes (only during final cutover). Zero data loss.
    - **Replaced:** old AWS Server Migration Service (SMS — deprecated).

??? question "Q11. What is AWS DataSync?"

    Automated data transfer between on-premises storage and AWS.

    - **Use for:** bulk/scheduled batch transfers. One-time migration.
    - **Supports:** on-prem NFS/SMB to S3/EFS/FSx. Also S3→S3, EFS→EFS.
    - **Speed:** up to 10 Gbps.

??? question "Q12. Which service handles SFTP-based file transfers to S3 or EFS?"

    AWS Transfer Family — managed SFTP, FTPS, FTP endpoints. Partners upload via SFTP to your managed endpoint → files go to S3.

    - **AWS manages:** server, HA, keys. You manage: users, bucket policy.

??? question "Q13. Well-Architected pillar focused on recovering from failures?"

    Reliability — recover automatically from failures, scale to meet demand.

    - **Design patterns:** Multi-AZ, Auto Scaling, tested backups, chaos engineering.

??? question "Q14. Well-Architected pillar focused on using right resources at right size?"

    Performance Efficiency — use resources efficiently.

    - **Principles:** democratize tech, go global in minutes, use serverless, experiment.

??? question "Q15. Well-Architected pillar focused on minimizing environmental impact?"

    Sustainability — added 2021. Right-size, maximize utilization, use managed services.

    - **AWS:** 100% renewable energy (2023), water positive 2030, net zero 2040.

??? question "Q16. What is Amazon SNS?"

    Simple Notification Service — pub/sub messaging. Publish to TOPIC → ALL subscribers receive simultaneously.

    - **Protocols:** email, SMS, HTTP, SQS, Lambda.
    - **Fan-out:** one message → multiple SQS queues simultaneously.

??? question "Q17. What does SNS stand for?"

    Simple Notification Service.

    - **S:** Simple (easy to use). N = Notification (push alerts). S = Service.

??? question "Q18. What is Amazon SQS?"

    Simple Queue Service — decoupling applications with message queues. Producer → Queue → Consumer POLLS for messages. Messages stored safely if consumer is down (up to 14 days).

??? question "Q19. Maximum retention period for SQS messages?"

    14 days. Default is 4 days. Minimum 1 minute.

    - **After max retention:** message deleted automatically regardless.

??? question "Q20. Difference between SNS and SQS?"

    - **SNS:** push to MANY subscribers simultaneously (fan-out). Message delivered once.
    - **SQS:** STORED in queue, ONE consumer per message, persists until processed.
    - **Combined pattern:** SNS → multiple SQS queues (fan-out + durability).

??? question "Q21. What is Amazon Kinesis?"

    Real-time streaming data collection and processing. High-volume streams from many sources simultaneously. Multiple consumers can read same stream.

    - **Kinesis Data Streams:** raw stream, you manage consumers.
    - **Kinesis Data Firehose:** managed delivery to S3/Redshift (near real-time).

??? question "Q22. Which service for processing real-time clickstream data?"

    Amazon Kinesis — designed for high-volume real-time streaming. Detect fraud in seconds vs batch processing next day.

??? question "Q23. What is AWS Step Functions?"

    Serverless workflow orchestration — coordinate Lambda and AWS services in visual state machine workflows.

    - **Features:** retry logic, error handling, parallel branches, human approval.
    - **Standard:** up to 1 year. Express: high-volume up to 5 minutes.

??? question "Q24. What is Amazon Lightsail?"

    Simple VPS platform with fixed monthly pricing. Pre-configured for WordPress, LAMP, Node.js, etc. Starting at $3.50/month.

    - **For:** beginners, small businesses, simple web apps, portfolio sites.

??? question "Q25. Who is Lightsail designed for?"

    Users wanting simplicity without deep cloud knowledge. Small businesses, freelancers, startup MVPs.

    - **NOT for:** complex architectures, auto-scaling enterprise apps.

??? question "Q26. Well-Architected pillar about cost waste and undifferentiated work?"

    Cost Optimization — avoid unnecessary costs, use managed services.

    - **"Undifferentiated heavy lifting":** work that doesn't make your product unique.

??? question "Q27. Which R for replacing on-premises HR software with Workday SaaS?"

    Repurchase — moving from self-managed app to commercial SaaS.

    - **Other examples:** on-prem CRM → Salesforce, on-prem email → Google Workspace.
    - **ITSM:** IT Service Management (ServiceNow, Jira are common tools).

??? question "Q28. What is the Well-Architected Tool?"

    Free tool reviewing your architecture against 6 pillars. Answer about 65 questions → get findings (High/Medium risk) → improvement plan.

    - **WAR:** Well-Architected Review (formal review with AWS Solution Architect).

??? question "Q29. Relationship between Trusted Advisor and Well-Architected?"

    - **Well-Architected:** theoretical best practices, manual review, done occasionally.
    - **Trusted Advisor:** automated checks against YOUR actual environment, daily.

    TA implements WA principles as automated real-time checks.

??? question "Q30. Critical app taking 2 years to re-architect. What to do now?"

    Retain (keep on-premises) OR Rehost to EC2 now while planning Refactor.

    - **Common pattern:** Rehost → stabilize → Replatform/Refactor over time.

??? question "Q31. Which CAF perspective covers risk management?"

    Governance perspective — portfolio management, risk, compliance, program management, benefits realization, financial management.

??? question "Q32. Which service fans out one message to multiple SQS queues?"

    Amazon SNS — publish to topic, multiple SQS queues subscribe. Each queue processes independently. One failure doesn't affect others.

??? question "Q33. Reliability pillar approach to designing for failure?"

    "Everything fails all the time" — Werner Vogels, AWS CTO. No single points of failure. Automate recovery. Test failure scenarios.

    - **Chaos engineering:** intentionally causing failures to test recovery.

??? question "Q34. Which R has highest ROI long-term but most effort?"

    Refactor — cloud-native re-architecture. 50-70% cost savings possible. Elasticity, pay-per-use, faster delivery.

??? question "Q35. What is AWS Application Discovery Service?"

    Discover on-premises servers before migration. Map dependencies. Closed to new customers, ends March 31, 2027. Replacement: AWS Transform. WebServer → AppServer → Database → must migrate all 3 together!

??? question "Q36. Difference between DataSync and Storage Gateway?"

    - **DataSync:** MIGRATION/TRANSFER — move data to AWS (one-time or scheduled batch).
    - **Storage Gateway:** ONGOING HYBRID — permanent connection, apps use S3 as local storage.

??? question "Q37. SQS queue type guaranteeing exactly-once processing and order?"

    FIFO (First-In-First-Out) queue.

    - **Standard:** at-least-once (may duplicate), unlimited throughput.
    - **FIFO:** exactly-once, strict order, up to 3,000 msg/sec.
    - **Use FIFO:** financial transactions, order processing, anything order-sensitive.

??? question "Q38. Standard SQS queue's delivery guarantee?"

    At-least-once delivery — messages may be delivered more than once. Apps must be idempotent (same result whether processed once or twice).

    - **Idempotent:** same result when done multiple times as when done once.

??? question "Q39. What is Amazon EventBridge?"

    Serverless event bus routing AWS events to targets automatically. Event (EC2 stops) → Rule (matches) → Target (Lambda, SNS, SSM automation). Formerly CloudWatch Events. Used for event-driven automation.

??? question "Q40. Well-Architected pillar covering CI/CD and monitoring?"

    Operational Excellence — run, monitor, and improve operations.

    - **Principles:** IaC, frequent small reversible changes, post-incident reviews.
    - **PIR:** Post-Incident Review (blameless, improve runbooks after incidents).

??? question "Q41. Company found 40% of servers unused. Which R?"

    Retire — decommission unused servers before migration.

    - **Saves:** migration effort, licensing costs, hardware refresh, security risk.

??? question "Q42. Replatforming to RDS instead of MySQL on EC2 provides?"

    - **Managed service benefits:** automatic patching, backups, Multi-AZ HA.

    No application code changes. Same MySQL engine. 9 hours/month freed per DB.

??? question "Q43. What is the CAF Operations perspective?"

    Ensuring cloud services are delivered per agreed business SLAs. Monitoring, incident management, DR testing, cloud operations model.

    - **CCoE:** Cloud Center of Excellence (team that sets cloud standards).

??? question "Q44. What does the CAF Platform perspective cover?"

    Building cloud platform architecture, landing zones, network topology.

    - **Application architecture:** microservices, containers, serverless patterns.

    Your VMware/SAN/storage expertise directly relevant here.

??? question "Q45. Which migration tool provides continuous replication for lift-and-shift?"

    AWS Application Migration Service (MGN) — continuous block-level replication. Install agent → replicate → test → cutover (minutes of downtime).

??? question "Q46. What is an SNS topic?"

    Logical communication channel. Publishers send to topic. Subscribers receive from topic. Like a TV channel — one broadcast, many viewers.

    - **Standard topics:** high throughput, unordered. FIFO topics: ordered, exactly-once.

??? question "Q47. Maximum message size in SQS?"

    1 MiB (was 256 KB until 2025). For larger payloads: store in S3, put the reference in SQS. The SQS Extended Client Library does this for you.

??? question "Q48. Service for serverless workflows coordinating Lambda and AWS services?"

    AWS Step Functions — visual workflow builder. Standard (up to 1 year, complex orchestration) or Express (up to 5 min, high volume event processing).

??? question "Q49. What is the CAF Business perspective?"

    Align cloud investment with business goals.

    - **Business case:** TCO analysis, expected savings.
    - **Success metrics:** cost per transaction, time-to-market, availability %.

??? question "Q50. Most appropriate R for legacy mainframe with no cloud equivalent?"

    Retain — keep on-premises until viable migration path exists or app retired.

    - **Mainframe migration:** can take years. Plan, document, gradual replacement.
    - **Strangler fig pattern:** gradually replace old system piece by piece.

## Next

- [Day 10: More Services and Review](day-10.md)
- [The whole plan](index.md)
