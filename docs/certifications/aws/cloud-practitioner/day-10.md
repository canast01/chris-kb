---
tags:
  - aws
  - certifications
description: "AWS CLF-C02 day 10: AI, analytics and developer services, and a review of the most asked pairs, with 50 questions."
---
# CLF-C02 Day 10 — More Services and Review

<div class="kb-summary">
The smaller services, then a review of everything.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## Learn First

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
s: "Source\nfiles in S3"
g: "Glue\ncleans the data"
a: "Athena\nasks with SQL"
q: "Quick Sight\nshows charts"
s -> g -> a -> q
```

**AI services**

| Service | Does |
|---|---|
| Transcribe | Speech to text |
| Polly | Text to speech |
| Translate | Languages |
| Comprehend | Meaning and mood of a text |
| Lex | Chatbots |
| Rekognition | Pictures and videos |
| Textract | Text and tables from scans |
| Personalize | Recommendations |
| SageMaker | Build your own model |
| Bedrock | Use ready-made models for text and pictures |

**Data**

| Service | Does |
|---|---|
| Athena | SQL on files in S3 |
| Glue | Prepares data |
| EMR | Hadoop and Spark |
| Quick Sight | Charts |
| Lake Formation | Sets up a data lake |

**For developers:** CodeBuild builds and tests, CodeDeploy installs, CodePipeline connects the steps, X-Ray finds the slow part.

**For office work:** WorkSpaces is a whole desktop, WorkSpaces Applications is one program in the browser.

## Abbreviations

??? note "Open the list"

    | Acronym | Definition |
    |---|---|
    | `ML` | Machine Learning |
    | `AI` | Artificial Intelligence |
    | `NLP` | Natural Language Processing |
    | `OCR` | Optical Character Recognition |
    | `TTS` | Text-to-Speech |
    | `STT` | Speech-to-Text |
    | `BI` | Business Intelligence |
    | `IDE` | Integrated Development Environment |
    | `HDFS` | Hadoop Distributed File System |
    | `CI` | Continuous Integration |
    | `CD` | Continuous Delivery/Deployment |

## 50 Questions

Answer first, then tap the question to check.

??? question "Q1. Which AWS AI service converts speech to text?"

    Amazon Transcribe — STT. Takes audio, returns text transcript.

    - **Use for:** call center analytics, meeting notes, video subtitles.
    - **Features:** speaker identification, PII redaction from transcripts.

??? question "Q2. Which AWS AI service converts text to speech?"

    Amazon Polly — TTS. 60+ voices, 29 languages. Neural TTS = natural sound.

    - **Use for:** accessibility, e-learning narration, IVR systems, notifications.
    - **IVR:** Interactive Voice Response (phone menu systems).

??? question "Q3. Which analyzes images and videos for objects, faces, and scenes?"

    Amazon Rekognition — computer vision service.

    - **Detects:** objects, scenes, faces, celebrities, text in images, unsafe content.
    - **Videos:** track people across frames, detect activities.

??? question "Q4. Which service powers chatbots (same tech as Alexa)?"

    Amazon Lex — Natural Language Understanding. User speaks/types → Lex identifies intent and extracts slots (parameters).

    - **Integrates with:** Lambda, Amazon Connect, Slack, Facebook Messenger.

??? question "Q5. Service for building, training, and deploying ML models?"

    Amazon SageMaker — complete ML lifecycle platform. Data Wrangler (prepare) → Studio (build) → Training (train) → Endpoints (deploy). Pay only for compute when training runs.

??? question "Q6. Service extracting structured data from scanned documents?"

    Amazon Textract — OCR+ extracts key-value pairs, tables, forms.

    - **Regular OCR:** just raw text. Textract: structured JSON output.
    - **Use for:** invoice processing, tax form extraction, contract analysis.

??? question "Q7. Add product recommendations to e-commerce site?"

    Amazon Personalize — real-time personalized recommendations. Same ML as Amazon.com. Feed historical data → train model → query API. No ML expertise needed.

??? question "Q8. Service for serverless SQL queries on S3?"

    Amazon Athena — serverless, $5/TB scanned, standard SQL.

    - **Glue Data Catalog:** metadata store (schema definitions for S3 data).
    - **Parquet format:** columnar = scan less data = cheaper + faster.

??? question "Q9. What is AWS Glue?"

    Serverless ETL service — extract, transform, load data for analytics.

    - **Connects:** S3, RDS, DynamoDB → transforms → delivers to Redshift, S3.

    Runs on managed Spark. Glue Crawlers: auto-discover schema.

??? question "Q10. What is Amazon QuickSight (now Quick Sight in Amazon Quick)?"

    AWS BI (Business Intelligence) service. Interactive dashboards. Reads directly from S3, Athena, Redshift, RDS. Serverless. Pay per session. ML-powered anomaly detection built-in.

??? question "Q11. What is Amazon EMR?"

    Elastic MapReduce — managed Hadoop/Spark clusters for big data.

    - **AWS manages:** cluster setup, config, scaling. You manage: your code.
    - **Use Spot Instances for task nodes:** 90% savings on big data processing.

??? question "Q12. What is AWS CodePipeline?"

    - **Orchestrates complete CI/CD pipeline:** source → build → test → deploy.
    - **Integrates:** CodeCommit (source), CodeBuild (build), CodeDeploy (deploy).

    All automated — developer pushes code → production deployment.

??? question "Q13. Difference between CodeBuild and CodeDeploy?"

    - **CodeBuild:** BUILD + TEST code (CI). Input: source code. Output: artifact.
    - **CodeDeploy:** DEPLOY artifact (CD). Input: artifact. Output: running app.

??? question "Q14. What is AWS X-Ray?"

    Distributed tracing — trace requests through all microservices. Shows which service is slow/erroring.

    - **Service Map:** API GW (15ms) → Lambda (45ms) → RDS (890ms) ← PROBLEM!

??? question "Q15. What is AWS WorkSpaces?"

    Managed virtual desktop service (DaaS). Full Windows/Linux desktop in the cloud. Access from any device via browser.

    - **Use for:** remote work, contractors, regulated environments, call centers.

??? question "Q16. What is Amazon SES?"

    Simple Email Service — managed email at scale.

    - **Transactional:** "Your order shipped" (triggered by app).
    - **Bulk/marketing:** newsletters to 500K subscribers.
    - **Cost:** $0.10/1,000 emails.

??? question "Q17. Service for ML-powered intelligent enterprise search?"

    Amazon Kendra — understands natural language questions. Closed to new customers: new projects use Amazon Bedrock Knowledge Bases.

    - **"How many vacation days in first year?":** reads HR docs → returns direct answer.

    Not just keyword matching — understands context and intent.

??? question "Q18. What is AWS Lake Formation?"

    Set up and secure data lakes in days instead of months.

    - **Automates:** S3 setup, Glue crawlers, data catalog, access permissions.
    - **Column-level security:** restrict access to specific columns (hide SSNs).

??? question "Q19. What is WorkSpaces Applications (formerly AppStream 2.0)?"

    Stream specific applications via browser. No local install needed.

    - **Different from WorkSpaces (full desktop):** specific apps only.
    - **Use for:** expensive licensed software (AutoCAD), shared across users.

??? question "Q20. Which service for ML-based fraud detection?"

    Amazon Fraud Detector — ML models trained on fraud patterns. Closed to new customers since November 7, 2025. New projects: SageMaker, AWS WAF.

    - **Analyzes:** account age, location, device, time, amount → fraud score.
    - **Return:** fraud score + outcome (approve/review/block).

??? question "Q21. Key difference between CloudWatch and CloudTrail?"

    - **CloudWatch:** "How is infrastructure PERFORMING?" (metrics, CPU, latency).
    - **CloudTrail:** "WHO did WHAT to my infrastructure?" (API audit log).
    - **Exam:** "audit log" → CloudTrail. "CPU alarm" → CloudWatch.

??? question "Q22. Security Group vs NACL?"

    - **Security Group:** INSTANCE level, STATEFUL, ALLOW only.
    - **NACL:** SUBNET level, STATELESS, ALLOW + DENY.

    "Block specific IP" → NACL. "Open port 443 on EC2" → Security Group.

??? question "Q23. RDS Multi-AZ vs Read Replicas?"

    - **Multi-AZ:** SYNCHRONOUS, HIGH AVAILABILITY, automatic failover, cannot read standby (except Multi-AZ DB cluster).
    - **Read Replica:** ASYNCHRONOUS, PERFORMANCE, read scaling, any region.

    "Disaster recovery" → Multi-AZ. "Scale reads" → Read Replica.

??? question "Q24. When to use Spot Instances?"

    - **For fault-tolerant, interruptible workloads:** batch jobs, big data, CI/CD, rendering.
    - **NEVER for:** production databases, real-time apps (cannot be interrupted).

??? question "Q25. Difference between SNS and SQS?"

    - **SNS:** push to MANY simultaneously, fan-out, message lost if subscriber down.
    - **SQS:** STORED queue, one consumer per message, persists up to 14 days.

    "Send to multiple recipients" → SNS. "Decouple applications" → SQS.

??? question "Q26. Direct Connect vs VPN?"

    - **Direct Connect:** PRIVATE fiber, CONSISTENT performance, weeks, expensive.
    - **VPN:** ENCRYPTED internet, VARIABLE performance, hours, cheap.

    "Consistent performance" → DX. "Quick/cheap setup" → VPN.

??? question "Q27. GuardDuty vs Inspector vs Macie?"

    - **GuardDuty:** THREATS in account (ML, anomaly detection, threat intel).
    - **Inspector:** VULNERABILITIES in EC2/containers (CVE scanning).
    - **Macie:** SENSITIVE DATA in S3 (PII, credentials, financial data).

??? question "Q28. CloudFront vs Global Accelerator?"

    - **CloudFront:** CACHES content at edge, HTTP/HTTPS only, CDN.
    - **Global Accelerator:** ROUTES over AWS private network, TCP/UDP, static IPs.

    "Cache images globally" → CF. "Two static IPs for whitelist" → GA.

??? question "Q29. Secrets Manager vs Parameter Store?"

    - **Secrets Manager:** secrets + auto-rotation, $0.40/secret/month.
    - **Parameter Store:** config + secrets, FREE standard tier, no auto-rotation.

    "DB passwords with auto-rotation" → SM. "Config values" → PS.

??? question "Q30. S3 vs EBS vs EFS vs Instance Store?"

    - **S3:** object/unlimited. EBS: block/single-instance/persistent.
    - **EFS:** file/multi-instance/persistent. Instance Store: temporary/fastest.

    "Multiple EC2 share files" → EFS. "Database volume" → EBS.

??? question "Q31. Translate app into 50 languages?"

    Amazon Translate — neural machine translation, 75+ languages.

    - **Use for:** real-time chat translation, content localization, document translation.

??? question "Q32. Running Apache Spark jobs on large datasets?"

    Amazon EMR — managed Hadoop/Spark. Submit Spark job, AWS runs it. Core nodes process data. Task nodes (Spot Instances) for cost savings.

??? question "Q33. Build complete CI/CD pipeline using only AWS services?"

    CodeCommit (source) → CodeBuild (build/test) → CodeDeploy (deploy). CodePipeline orchestrates the entire flow end-to-end.

??? question "Q34. What is Amazon Cloud9?"

    Cloud-based browser IDE. Closed to new customers since July 2024.

    - **Today:** AWS Toolkit in VS Code or JetBrains, or AWS CloudShell in the browser.

??? question "Q35. Service providing NLP for sentiment and entity extraction?"

    Amazon Comprehend — NLP for text analysis.

    - **Sentiment:** positive/negative/neutral/mixed.
    - **Entities:** PERSON, ORGANIZATION, LOCATION, DATE.

    Key phrases, language detection, topic modeling.

??? question "Q36. Difference between Kinesis Data Streams and Firehose?"

    - **Data Streams:** real-time (ms), you write consumers, multiple readers, replay.
    - **Firehose:** near real-time (60s buffer), managed delivery, one destination, simpler.
    - **Use Streams:** need replay, multiple consumers, custom processing.
    - **Use Firehose:** just deliver to S3/Redshift/OpenSearch easily.

??? question "Q37. Which service sends push notifications to mobile devices?"

    Amazon SNS — supports APNs (Apple) and FCM (Android/Google).

    - **APNs:** Apple Push Notification service. FCM = Firebase Cloud Messaging.

??? question "Q38. Which pillar covers encryption, least privilege, MFA?"

    Security pillar — protect data, systems, and assets. Implement strong identity, enable traceability, apply security at all layers.

??? question "Q39. Which pillar covers Multi-AZ, Auto Scaling, backups?"

    Reliability pillar — recover from failures, scale dynamically. Design for failure. Automate recovery. Test recovery procedures.

??? question "Q40. What does Replatform mean?"

    "Lift, tinker, and shift" — minor optimization, no re-architecture. App code unchanged. Architecture mostly same. Operations improved.

    - **Examples:** EC2 MySQL → RDS MySQL. Tomcat EC2 → Elastic Beanstalk.

??? question "Q41. Hadoop on-premises. AWS equivalent?"

    Amazon EMR (Elastic MapReduce) — managed Hadoop/Spark on AWS. You submit jobs. AWS manages cluster, scaling, OS. Store data in S3 (not HDFS). Use Spot for 90% savings.

??? question "Q42. What is Amazon Forecast?"

    ML time-series forecasting. Demand, staffing, energy predictions. Closed to new customers since July 2024. New projects: SageMaker Canvas.

??? question "Q43. Which developer tool finds performance bottlenecks in microservices?"

    AWS X-Ray — distributed tracing. Service Map shows latency per service. Each request traced through ALL services it touches.

??? question "Q44. Three AWS pricing fundamentals?"

    1. Pay as you go (variable, no upfront).
    2. Save when you reserve (1-3 year commit = 72% off).
    3. Pay less as you use more (volume discounts — S3 tiers).

??? question "Q45. Is data transfer into AWS free?"

    YES — data transfer IN from the internet is FREE. Data OUT costs money (about $0.09/GB to internet).

    - **EXAM SHORTCUT:** Data IN = Free. Data OUT = Costs.

??? question "Q46. What is AWS CAF?"

    Cloud Adoption Framework. 6 perspectives: Business, People, Governance, Platform, Security, Operations.

    - **Memory:** "Business People Go Play Soccer Online"

??? question "Q47. Which S3 class is cheapest with 12-hour retrieval?"

    S3 Glacier Deep Archive — $0.00099/GB/month. 12-hour retrieval. 180-day min.

    **Storage class order (cheapest last):**

    Standard → Intelligent → Standard-IA → One Zone-IA → Glacier Instant → Glacier Flexible → Glacier Deep Archive.

??? question "Q48. What does a NAT Gateway allow?"

    Private subnet instances initiate OUTBOUND internet connections. Internet CANNOT initiate inbound connections to private instances. Must be in PUBLIC subnet. One per AZ for HA.

??? question "Q49. Which support plan includes a dedicated TAM?"

    Enterprise Support ($5,000+/month) — dedicated TAM. Unified Operations too.

    - **Business Support+:** no TAM.

??? question "Q50. What is the principle of least privilege?"

    Grant only minimum permissions needed for the job.

    - **Start:** zero permissions. Add: only what's needed. Review: remove unused.
    - **If compromised with least privilege:** minimal blast radius.

## Next

- [The last four days](final-days.md)
- [The whole plan](index.md)
