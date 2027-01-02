---
tags:
  - aws
  - certifications
description: "AWS CLF-C02 day 2: the shared responsibility model and IAM users, groups, roles and policies, with 50 questions."
---
# CLF-C02 Day 2 — Shared Responsibility and IAM

<div class="kb-summary">
Who is responsible for what, and who may do what. This is a big part of the exam.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## Learn First

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "You: security IN the cloud\ndata, access, settings"
a: "AWS: security OF the cloud\nbuildings, hardware, network"
c -> a: "runs on"
```

| Service | You | AWS |
|---|---|---|
| EC2 | Operating system updates, security groups, data | Hardware, hypervisor |
| RDS | Data, access, settings | Operating system and database updates |
| S3 | Who can see the files | Everything below |
| Lambda | Your code and its rights | Everything below |

**IAM is free, and the same in all Regions.**

| Part | What it is |
|---|---|
| Root user | The first account, can do everything. Turn on MFA, and don't use it daily |
| User | One person. Starts without any rights |
| Group | Users with the same rights. A group can't contain groups |
| Role | Rights for a short time, for a service or another account. **Best for EC2:** no keys on the server |
| Policy | The rules, in JSON |
| MFA | Password plus a code from a device |

**Deny always wins over Allow.** And give only the rights that somebody needs (least privilege).

## Abbreviations

??? note "Open the list"

    | Acronym | Definition |
    |---|---|
    | `IAM` | Identity and Access Management |
    | `MFA` | Multi-Factor Authentication |
    | `SRM` | Shared Responsibility Model |
    | `ARN` | Amazon Resource Name (unique ID for every AWS resource) |
    | `JSON` | JavaScript Object Notation (text format for policies) |
    | `SSO` | Single Sign-On |
    | `STS` | Security Token Service (issues temporary credentials) |
    | `AD` | Active Directory (Microsoft's user directory system) |
    | `SAML` | Security Assertion Markup Language (federation standard) |
    | `KMS` | Key Management Service |
    | `SCP` | Service Control Policy |
    | `OU` | Organizational Unit |
    | `CloudTrail` | AWS API audit logging service |
    | `CloudWatch` | AWS monitoring and metrics service |

## 50 Questions

Answer first, then tap the question to check.

??? question "Q1. What is the AWS Shared Responsibility Model?"

    - **AWS:** Security OF the cloud (physical infra, hardware, hypervisor).
    - **Customer:** Security IN the cloud (data, IAM, OS, apps, network config).

??? question "Q2. Who patches the OS on an EC2 instance?"

    The CUSTOMER. On EC2 you manage the guest OS including patching.

    - **Guest OS:** OS running INSIDE your VM (Windows/Linux you installed).
    - **Host OS:** AWS hypervisor layer (Nitro/Xen — AWS manages this).

    | Layer | Who patches it? |
    |---|---|
    | Guest operating system | **You** |
    | Hypervisor (Nitro) | AWS |
    | Physical server | AWS |

??? question "Q3. Who patches the database engine on RDS?"

    AWS. RDS is a managed service — AWS handles OS and DB patching.

    **RDS vs EC2 DATABASE:**

    - **RDS:** AWS patches OS + DB engine. YOU manage data, schema, access.
    - **EC2:** YOU patch everything. More control, more work.

??? question "Q4. Who is responsible for physical security of AWS data centers?"

    AWS. Always AWS. You never visit or touch AWS hardware.

    - **AWS uses:** armed guards, biometrics, cameras, unmarked buildings.

??? question "Q5. Customer stores sensitive data in S3. Who encrypts it?"

    AWS encrypts every new object by default since January 2023 (SSE-S3). The CUSTOMER chooses stronger options (SSE-KMS, own keys), controls access and encrypts data before upload if needed.

    - **SSE:** Server-Side Encryption
    - **KMS:** Key Management Service (manages encryption keys)
    - **Encryption:** Converting readable data to scrambled form.

??? question "Q6. Who configures security group rules on EC2?"

    The CUSTOMER. Network configuration is always customer responsibility.

??? question "Q7. What does “security OF the cloud” mean?"

    AWS responsibility — physical facilities, hardware, hypervisor, global infrastructure, managed service underlying infrastructure.

??? question "Q8. What does “security IN the cloud” mean?"

    Customer responsibility — data, IAM, OS patching, app code, security groups, NACLs, VPC config, encryption choices.

??? question "Q9. For Lambda, what is the customer responsible for?"

    Function code and IAM roles/permissions. AWS manages all infrastructure, OS, runtime, scaling.

    - **Lambda:** AWS serverless compute. You upload code, AWS runs it.
    - **Serverless:** no servers for YOU to manage.

??? question "Q10. Which is ALWAYS AWS's responsibility? A) Encrypting customer data B) Managing IAM passwords C) Physical decommissioning of storage hardware D) Patching guest OS on EC2"

    C — Physical decommissioning. AWS wipes/destroys old disks.

    - **DoD:** Department of Defense (military-grade data wiping standard).

??? question "Q11. What is the AWS root user?"

    The identity created when account first opens. Complete unrestricted access to everything. Cannot be deleted.

    Like "sa" in SQL Server or "root" in Linux — don't use daily.

??? question "Q12. Best practice for AWS root user?"

    Enable MFA immediately. Create IAM admin user for daily work. Only use root for tasks that specifically require it.

??? question "Q13. Which tasks require root user?"

    Change account settings/email, close account, change support plan, restore deleted IAM admin, enable MFA delete on S3.

    - **Everything else:** use IAM users or roles.

??? question "Q14. What does IAM stand for?"

    Identity and Access Management.

    - **Identity:** WHO are you?  Access Management = WHAT can you do?

    FREE service. GLOBAL (not region-specific).

??? question "Q15. Is IAM regional or global?"

    GLOBAL. IAM users, groups, roles, policies work across all regions.

    - **GLOBAL services:** IAM, Route 53, CloudFront, WAF
    - **REGIONAL services:** EC2, S3, RDS, VPC, Lambda

??? question "Q16. What permissions does a new IAM user have by default?"

    NONE. Zero permissions. Must be explicitly granted.

    - **Principle of least privilege:** start with nothing, add only what's needed.

??? question "Q17. What is the principle of least privilege?"

    Grant users only the minimum permissions needed for their job.

    - **If credentials are stolen:** minimal damage possible.

??? question "Q18. What is an IAM Group?"

    Collection of IAM users. Attach policies to groups, not individuals. New person joins → add to group → instantly gets all permissions. Person leaves → remove from group → instantly loses permissions.

??? question "Q19. Can an IAM group contain other IAM groups?"

    NO. Groups contain only users, never other groups. A user CAN belong to multiple groups simultaneously.

??? question "Q20. What is an IAM Role?"

    Temporary identity not tied to a specific person.

    - **Assumed by:** EC2 instances, Lambda functions, cross-account access.
    - **Best practice:** use roles for EC2 apps instead of access keys.

    - **USER:** permanent identity for a specific person.
    - **ROLE:** like a hat anyone can put on temporarily.

??? question "Q21. When to use IAM Role vs access keys for EC2?"

    ALWAYS use IAM Role. Never store access keys on EC2.

    - **Roles:** no credentials stored, auto-rotate, easy to update.
    - **Access keys on EC2:** security risk if instance compromised.

??? question "Q22. What is an IAM Policy?"

    JSON document defining permissions — Allow or Deny specific actions on specific resources.

    - **Example:** {"Effect":"Allow","Action":"s3:GetObject","Resource":"\*"}
    - **ARN:** Amazon Resource Name (unique identifier for every AWS resource)

??? question "Q23. Three types of IAM policies?"

    AWS managed (created by AWS), customer managed (created by you), inline (embedded directly in a user/role, not reusable).

??? question "Q24. What is MFA?"

    Multi-Factor Authentication.

    - **Multi:** more than one. Factor = proof of identity.

    Password (something you know) + Device (something you have). Even if password stolen, attacker needs your physical device.

??? question "Q25. Which MFA type uses a smartphone app?"

    Virtual MFA device — Google Authenticator or Authy generates

    - **TOTP:** Time-based One-Time Password (6-digit code, changes every 30s).

??? question "Q26. Developer needs to make API calls from laptop. What credentials?"

    Access keys — Access Key ID (like username) + Secret Access Key (like password, shown ONCE at creation).

    - **CLI:** Command Line Interface  SDK = Software Development Kit
    - **API:** Application Programming Interface

??? question "Q27. Best practice for access keys?"

    Never share. Never put in code. Never commit to Git. Use IAM roles instead when possible. Rotate every 90 days.

    - **Git:** version control system (code repository).

??? question "Q28. All developers need S3 read access. Most efficient approach?"

    Create Developers IAM group, attach S3 read policy to group, add all developers to group. One policy update affects all.

??? question "Q29. Which is TRUE about IAM? A) $0.01/user/month B) Regional service C) New users have no permissions D) Use root daily"

    C — new IAM users have ZERO permissions by default.

??? question "Q30. EC2 app needs to read from DynamoDB. Correct approach?"

    Create IAM Role with DynamoDB read permissions, attach to EC2.

    - **DynamoDB:** AWS's managed NoSQL database (serverless, ms performance).
    - **NoSQL:** Not only SQL (flexible schema, key-value store).

??? question "Q31. Difference between authentication and authorization?"

    - **Authentication:** verifying WHO you are (login/identity).
    - **Authorization:** determining WHAT you can do (permissions).

??? question "Q32. Which is correct about IAM policies? A) Deny always overrides Allow B) Allow overrides Deny C) They cancel each other D) Users have Allow by default"

    A — DENY ALWAYS OVERRIDES ANY ALLOW. The golden IAM rule.

??? question "Q33. User in two groups: one allows S3, one denies S3. Can user access?"

    NO. Explicit Deny always wins. S3 access denied.

??? question "Q34. What is federated identity in IAM?"

    External identity providers (like Active Directory, Google) can assume IAM roles via SAML. No separate IAM users needed per person.

    - **SSO:** Single Sign-On (log in once, access multiple systems).
    - **AD:** Active Directory (Microsoft's user directory).

??? question "Q35. Which service provides SSO across multiple AWS accounts?"

    AWS IAM Identity Center (formerly AWS SSO).

??? question "Q36. Lost MFA device for root account?"

    Contact AWS Support to recover access. Can take DAYS. This is why storing root credentials safely is critical.

??? question "Q37. IMMEDIATELY after creating a new AWS account? A) Create 10 IAM users B) Enable MFA on root C) Delete root D) Create S3 buckets"

    B — Enable MFA on root IMMEDIATELY.

??? question "Q38. What is an access key composed of?"

    Access Key ID (starts with AKIA, 20 chars, like username) + Secret Access Key (40 chars random, like password, shown ONCE).

    - **If secret key lost:** create new key pair, cannot retrieve old one.

??? question "Q39. Can you retrieve a Secret Access Key after creation?"

    NO. Only viewable once at creation. If lost, create new key pair.

??? question "Q40. Best IAM entity to grant third party temporary access?"

    IAM Role with cross-account trust policy.

    - **STS:** Security Token Service (issues temporary credentials).

    They assume the role, get temp creds that expire automatically.

??? question "Q41. What is AWS Organizations?"

    Manage multiple AWS accounts centrally with consolidated billing, volume discounts, and Service Control Policies (SCPs).

    - **OU:** Organizational Unit (folder for grouping accounts).

??? question "Q42. What are Service Control Policies (SCPs)?"

    IAM policies at organizational level setting MAXIMUM permission limits for accounts. SCPs can only RESTRICT, never GRANT permissions.

??? question "Q43. Who manages the hypervisor in EC2?"

    AWS. The virtualization layer is always AWS's responsibility. AWS uses Nitro hypervisor (like VMware ESXi but AWS's own).

??? question "Q44. IAM feature that enforces strong passwords?"

    IAM Password Policy — set minimum length, complexity, expiry, rotation period, password history (prevent reuse).

??? question "Q45. Which is customer's responsibility for RDS? A) Patching DB engine B) Managing EC2 instance C) Configuring security group rules D) Physical security"

    C — Customer configures security groups and network access for RDS.

??? question "Q46. Type of policy to grant EC2 permission to write to S3?"

    IAM Role with S3 write policy, attached to EC2 as instance profile.

    - **Instance Profile:** container that passes IAM Role to EC2.

??? question "Q47. Can you attach multiple IAM policies to one user?"

    YES. All policies combined. Any DENY = final answer DENY.

??? question "Q48. Difference between IAM user and IAM role?"

    - **User:** permanent identity for a specific person.
    - **Role:** temporary identity assumed by services or users.

??? question "Q49. Which service logs all API calls in your AWS account?"

    AWS CloudTrail — WHO made what API call, when, from where.

    - **CloudTrail answers:** WHO, WHAT, WHEN, WHERE for every action.

??? question "Q50. Who is responsible for enabling CloudTrail?"

    The CUSTOMER. AWS provides the service but YOU must enable it. AWS never monitors your account FOR you — you set it up.

## Next

- [Day 3: Compute](day-03.md)
- [The whole plan](index.md)
