---
tags:
  - aws
  - certifications
description: "AWS CLF-C02 day 7: GuardDuty, Inspector, Macie, KMS, CloudTrail, Config, Shield and WAF, with 50 questions."
---
# CLF-C02 Day 7 — Security Services

<div class="kb-summary">
Many services with similar names. Learn one word for each.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## Learn First

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "What is the question?" {shape: diamond}
t: "CloudTrail\nWho did it?"
w: "CloudWatch\nHow is it running?"
c: "Config\nHow was it set?"
q -> t
q -> w
q -> c
```

| Service | One word |
|---|---|
| GuardDuty | **Attacks.** Reads logs, needs no agent on servers for this |
| Inspector | **Weak spots** in software |
| Macie | **Personal data** in S3 |
| Security Hub | **All findings** in one place |
| Detective | **Looking into** a finding |
| Shield | **DDoS.** Standard is free, Advanced costs $3,000 or more a month |
| WAF | **Web attacks,** such as SQL injection |
| KMS | **Keys** for encryption |
| Secrets Manager | **Passwords,** changes them by itself |
| Parameter Store | **Settings,** standard is free |
| ACM | **Certificates** |
| Cognito | **Sign-in** for the users of your app |
| Artifact | **Papers** for the auditor |
| Trusted Advisor | **Advice** on cost, security and limits |

CloudTrail shows the last 90 days without any setup. To keep more, make a *trail* to S3.

CloudWatch sees the processor and the network of a server. **Memory needs an agent.**

## Abbreviations

??? note "Open the list"

    | Acronym | Definition |
    |---|---|
    | `KMS` | Key Management Service (encryption key management) |
    | `CMK` | Customer Master Key (encryption key in KMS) |
    | `HSM` | Hardware Security Module (dedicated crypto hardware) |
    | `PII` | Personally Identifiable Information (name, SSN, DOB, etc.) |
    | `PHI` | Protected Health Information (medical records) |
    | `ACM` | AWS Certificate Manager (free SSL/TLS certs) |
    | `CSR` | Certificate Signing Request |
    | `CA` | Certificate Authority (issues digital certificates) |
    | `SOC` | Service Organization Control (audit reports) |
    | `PCI DSS` | Payment Card Industry Data Security Standard |
    | `HIPAA` | Health Insurance Portability and Accountability Act |
    | `GDPR` | General Data Protection Regulation (EU) |
    | `BAA` | Business Associate Agreement (HIPAA contract) |
    | `NDA` | Non-Disclosure Agreement |
    | `CVE` | Common Vulnerabilities and Exposures (database of known vulns) |
    | `RCE` | Remote Code Execution (critical vulnerability type) |
    | `SSRF` | Server-Side Request Forgery (web attack type) |

## 50 Questions

Answer first, then tap the question to check.

??? question "Q1. What does AWS KMS do?"

    Creates and manages encryption keys (CMKs) used to encrypt data. Keys stored securely in HSM hardware. Access controlled by IAM. Every use logged in CloudTrail. Auto-rotation annually.

    - **HSM:** Hardware Security Module (physical hardware for crypto keys).

??? question "Q2. What does CloudTrail record?"

    Every API call in your AWS account — every action (console click, CLI command, SDK call). Records: WHO, WHAT, WHEN, WHERE (IP address).

??? question "Q3. Is CloudTrail enabled by default?"

    YES — 90-day event history free in console.

    - **For long-term:** create Trail to deliver logs to S3 bucket.
    - **Management events:** control plane (creating/deleting resources).
    - **Data events:** S3 reads/writes (extra cost).

??? question "Q4. Difference between CloudTrail and CloudWatch?"

    - **CloudTrail:** "WHO did WHAT?" — API audit log.
    - **CloudWatch:** "HOW is it performing?" — metrics (CPU, latency, errors).
    - **Exam:** "audit log" = CloudTrail. "CPU alarm" = CloudWatch.

??? question "Q5. Difference between CloudTrail and AWS Config?"

    - **CloudTrail:** WHO made API calls (activity).
    - **Config:** WHAT resources looked like before/after (configuration history + compliance).
    - **Use both:** Config = WHAT changed. CloudTrail = WHO changed it.

??? question "Q6. Who changed a security group last Tuesday?"

    AWS CloudTrail — records all API calls including SG modifications.

    - **Filter by:** EventName=AuthorizeSecurityGroupIngress, date range.

??? question "Q7. Verify EC2 instances always used encrypted EBS volumes?"

    AWS Config — tracks configuration history and runs compliance rules.

    - **Rule:** ec2-ebs-encryption-by-default.

??? question "Q8. What does Amazon GuardDuty do?"

    Intelligent threat detection using ML, anomaly detection, and threat intel.

    - **Detects:** compromised credentials, cryptomining, port scanning, data exfiltration.
    - **Analyzes:** CloudTrail, VPC Flow Logs, DNS logs. No agents needed.

??? question "Q9. Does GuardDuty require agents on EC2?"

    NO. Fully managed. Reads logs that already exist. Enable → click "Enable" → monitoring starts. No software to install.

??? question "Q10. What does Amazon Inspector do?"

    Automated vulnerability assessment for EC2 and container images.

    - **Finds:** unpatched CVEs, network exposure (open ports), software vulns.
    - **CVE:** Common Vulnerabilities and Exposures (public database of security flaws).
    - **RCE:** Remote Code Execution (attacker runs code on your server).

??? question "Q11. What does Amazon Macie do?"

    ML to discover and protect sensitive data (PII, credentials) in S3.

    - **Finds:** SSNs, credit card numbers, AWS access keys, medical records.
    - **PII:** Personally Identifiable Information.

??? question "Q12. What is AWS Security Hub?"

    Central security dashboard aggregating findings from multiple services.

    - **Combines:** GuardDuty, Inspector, Macie, Config, IAM Analyzer, third-party.

    CSPM compliance checks. Multi-account support.

    - **CSPM:** Cloud Security Posture Management.

??? question "Q13. Difference between Shield Standard and Advanced?"

    - **Standard:** FREE, automatic, ALL customers, Layers 3 and 4.
    - **Advanced:** $3,000+/month, Layer 7 app DDoS, 24/7 DRT team, cost protection.
    - **SYN flood:** DDoS attack type (send many SYN packets without completing handshake).

??? question "Q14. What does AWS WAF protect against?"

    SQL injection, XSS, rate limiting, bot attacks at Layer 7.

    - **Works with:** CloudFront, ALB, API Gateway.
    - **AWS Managed Rules:** pre-built for common threats. Custom rules: you write.

??? question "Q15. Which services can AWS WAF protect?"

    CloudFront (edge), Application Load Balancer (regional), API Gateway.

??? question "Q16. What is AWS Secrets Manager?"

    Store, rotate, and manage secrets (DB passwords, API keys, tokens). AUTO-ROTATION built in for RDS, Redshift, DocumentDB. $0.40/secret/month. No credentials hardcoded in code.

??? question "Q17. Benefit of Secrets Manager over storing credentials in code?"

    Never hardcoded. Auto-rotation without code changes. Full audit trail. Access via IAM. Encrypted at rest (KMS).

??? question "Q18. Difference between Secrets Manager and Parameter Store?"

    - **Secrets Manager:** built for secrets, auto-rotation, $0.40/secret/month.
    - **Parameter Store:** config + secrets, FREE standard tier, no auto-rotation.
    - **Use SM:** DB passwords with rotation needed.
    - **Use PS:** app config values, feature flags, connection strings.

??? question "Q19. What does ACM provide?"

    Free SSL/TLS certificates for AWS services with automatic renewal. Never pay for cert, never worry about expiry.

    - **Works with:** CloudFront, ALB, API Gateway.
    - **SSL/TLS:** protocol for encrypting data in transit (HTTPS).

??? question "Q20. What is Amazon Cognito?"

    User authentication for web/mobile apps.

    - **User Pools:** authentication (sign-up, sign-in, MFA, social login).

    Returns JWT tokens (not AWS credentials).

    - **Identity Pools:** authorization (exchange JWT for temporary AWS credentials).
    - **OAuth:** Open Authorization standard for social login.

??? question "Q21. What is AWS Artifact?"

    Portal providing access to AWS compliance reports and certifications.

    - **Download:** SOC 1/2/3, PCI DSS, ISO 27001, FedRAMP, HIPAA BAA.

    FREE. No waiting. Download in minutes for auditors.

??? question "Q22. Company needs compliance reports proving AWS is PCI compliant?"

    AWS Artifact — download PCI DSS Attestation of Compliance directly.

    - **PCI DSS:** Payment Card Industry Data Security Standard.

??? question "Q23. What does Trusted Advisor check?"

    **Six categories:**

    1. Cost Optimization (oversized instances)
    2. Performance (IOPS limits)
    3. Security (public S3 buckets, open ports)
    4. Fault Tolerance (no Multi-AZ on RDS)
    5. Service Limits/Quotas (approaching limits)
    6. Operational Excellence (logging, alarms)

??? question "Q24. Which Trusted Advisor checks are free?"

    All service limit checks, plus some security and fault tolerance checks (for example open ports, public S3 buckets, root MFA). All checks need Business Support+ or higher.

??? question "Q25. Which support plan gives access to ALL Trusted Advisor checks?"

    Business Support+ (from $29/month), Enterprise ($5,000+) or Unified Operations ($50,000+).

??? question "Q26. Startup left S3 bucket publicly accessible. Which alerts them?"

    Trusted Advisor (security check) and AWS Config (rule).

    - **Also:** S3 Block Public Access (account-level prevention setting).

??? question "Q27. How does GuardDuty detect threats?"

    ML behavior baseline + anomaly detection + threat intelligence feeds.

    - **Learns:** "admin always logs in from New York at 9 AM"
    - **Detects:** "admin login from Russia at 3 AM" → HIGH severity alert.

??? question "Q28. Which service monitors CPU and alerts when it exceeds 80%?"

    Amazon CloudWatch — create metric alarm on CPUUtilization.

    - **Alarm states:** OK, ALARM, INSUFFICIENT_DATA.

    Memory metrics require CloudWatch Agent (not available by default).

??? question "Q29. What is a CloudWatch Alarm?"

    Notification triggered when metric crosses a threshold.

    - **Actions:** SNS notification, Auto Scaling, EC2 action.
    - **SNS:** Simple Notification Service (sends to email, SMS, etc.).

??? question "Q30. What is Amazon EventBridge?"

    Serverless event bus connecting AWS services with automation. Event (EC2 stopped, S3 upload) → Rule → Target (Lambda, SNS, SSM).

??? question "Q31. Ensure all S3 buckets are encrypted. Which service?"

    - **AWS Config with rule:** s3-bucket-server-side-encryption-enabled.
    - **Auto-remediation:** detects non-compliant → automatically enables encryption.

??? question "Q32. Single view of security across all AWS accounts?"

    AWS Security Hub — aggregate all security findings into one dashboard. Security account as admin → all member accounts feed findings in.

??? question "Q33. What logs does GuardDuty analyze?"

    CloudTrail event logs + VPC Flow Logs + Route 53 DNS query logs. No additional setup needed — these logs already exist.

??? question "Q34. Difference between CloudWatch and CloudTrail for EC2?"

    - **CloudWatch:** CPU, memory, network, disk performance (HOW running).
    - **CloudTrail:** who started/stopped/modified instances (ACTIONS taken).

??? question "Q35. What is AWS Systems Manager?"

    Manage EC2 infrastructure at scale.

    - **Session Manager:** browser-based shell, no SSH keys or open port 22.
    - **Run Command:** execute scripts on 1000s of instances at once.
    - **Patch Manager:** automate OS patching with maintenance windows.

??? question "Q36. Which CloudWatch metric requires agent (NOT available by default)?"

    Memory utilization — AWS cannot see inside guest OS without agent.

    - **Default metrics:** CPU, Network, Disk I/O.
    - **Memory/disk utilization:** require CloudWatch Agent installed on EC2.

??? question "Q37. Purpose of KMS key rotation?"

    Auto-rotates key material annually. Key ID stays same. Old data still decryptable (KMS keeps old versions). Limits exposure window if key is ever compromised.

??? question "Q38. Company wants to auto-rotate RDS passwords every 30 days?"

    AWS Secrets Manager — built-in RDS rotation, configurable schedule. Updates password in RDS and in Secrets Manager. App unchanged.

??? question "Q39. Difference between AWS managed keys and customer managed keys?"

    - **AWS managed:** auto-created by service, FREE, cannot customize, no audit.
    - **Customer managed:** you create, $1/month, customize policy, full CloudTrail audit.

??? question "Q40. Which service detects IAM credentials used from unusual location?"

    Amazon GuardDuty — ML detects anomalous credential usage. Login from Russia when user always logs in from New York → HIGH severity.

??? question "Q41. What does Macie specifically look for in S3?"

    PII (SSN, passport, driver's license), financial data (credit cards, bank accounts), credentials (AWS access keys, private keys, HTTP auth), medical records (PHI).

??? question "Q42. Compliance frameworks accessible via AWS Artifact?"

    SOC 1/2/3, PCI DSS, ISO 27001/27017/27018/9001, FedRAMP, GDPR, ITAR, HIPAA BAA.

??? question "Q43. Developer hardcoded RDS password in code. Recommended fix?"

    1. Rotate password immediately (it may be compromised via Git).
    2. Store in Secrets Manager.
    3. Update app to call Secrets Manager API at runtime.
    4. Enable auto-rotation every 90 days.

??? question "Q44. What is an AWS Config Rule?"

    Evaluates whether resources comply with your configuration policies.

    - **AWS managed:** 300+ pre-built rules.
    - **Custom:** Lambda function with your compliance logic.

??? question "Q45. Full history of changes to EC2 security group over past year?"

    AWS Config — configuration timeline showing before/after for every change. CloudTrail tells WHO changed it. Config tells WHAT changed.

??? question "Q46. What is Amazon Detective?"

    Security investigation tool. Visualizes findings from GuardDuty.

    - **Shows:** IP relationships, API call patterns, connections between events.

    Reduces investigation from hours to minutes.

??? question "Q47. Difference between Cognito User Pool and Identity Pool?"

    - **User Pool:** authentication (who are you?) → returns JWT tokens.
    - **Identity Pool:** authorization (here are your AWS permissions) → temp AWS creds.

??? question "Q48. What is VPC Flow Logs?"

    Captures network traffic metadata. Does NOT capture packet content.

    - **Records:** source IP, dest IP, ports, protocol, bytes, ACCEPT/REJECT.
    - **Send to:** CloudWatch Logs, S3, Kinesis Firehose.

??? question "Q49. What is the AWS Security Token Service (STS)?"

    Issues temporary, limited-privilege credentials for IAM roles.

    - **Temp credentials:** Access Key ID + Secret Key + Session Token + Expiration.
    - **Used by:** EC2 instance roles, cross-account access, federation.

??? question "Q50. Company considering AWS migration needs compliance certs. Where?"

    AWS Artifact — immediate access to all AWS compliance documentation. Log in → download → give to auditor. 5 minutes total. FREE.

## Next

- [Day 8: Management and Pricing](day-08.md)
- [The whole plan](index.md)
