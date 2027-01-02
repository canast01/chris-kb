---
tags:
  - aws
  - certifications
description: "AWS CLF-C02 day 4: S3 storage classes, EBS, EFS, FSx, instance store and Storage Gateway, with 50 questions."
---
# CLF-C02 Day 4 — Storage

<div class="kb-summary">
S3 and its classes, and when to use EBS, EFS or something else.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## Learn First

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "What do you store?" {shape: diamond}
s: "S3\nfiles"
e: "EBS\none server"
f: "EFS\nmany servers"
q -> s
q -> e
q -> f
```

| Storage | Type | Remember |
|---|---|---|
| S3 | Objects | No size limit in total. One object up to 50 TB |
| EBS | Disk | Same AZ as the server. Stays when the server stops |
| Instance store | Disk inside the host | Fastest. **Lost** when the server stops |
| EFS | Shared folder, Linux | Many servers, several AZs |
| FSx | Shared folder | For Windows, NetApp ONTAP, Lustre, OpenZFS |
| Storage Gateway | Bridge | Your data center uses S3 like local storage |

**S3 classes, from often used to archive**

| Class | Keep at least | Remember |
|---|---|---|
| Standard | | Used often |
| Intelligent-Tiering | | You don't know how often |
| Standard-IA | 30 days | Rarely used, but needed at once |
| One Zone-IA | 30 days | Only one AZ. Only for data you can make again |
| Glacier Instant Retrieval | 90 days | Archive, needed at once |
| Glacier Flexible Retrieval | 90 days | Archive, minutes to hours |
| Glacier Deep Archive | 180 days | Cheapest, 12 hours |

**S3 tools:** versioning (against deletion), lifecycle rules (move or delete by age), replication (copy to another Region), Object Lock (nobody can change it).

## Abbreviations

??? note "Open the list"

    | Acronym | Definition |
    |---|---|
    | `S3` | Simple Storage Service (object storage) |
    | `EBS` | Elastic Block Store (block storage for EC2) |
    | `EFS` | Elastic File System (managed NFS) |
    | `NFS` | Network File System (Linux shared file protocol) |
    | `SMB` | Server Message Block (Windows file sharing) |
    | `IOPS` | Input/Output Operations Per Second |
    | `SSD` | Solid State Drive (fast flash storage) |
    | `HDD` | Hard Disk Drive (slower spinning disk) |
    | `WORM` | Write Once Read Many (immutable storage compliance) |
    | `CRR` | Cross-Region Replication |
    | `SRR` | Same-Region Replication |
    | `SSE` | Server-Side Encryption |
    | `AES` | Advanced Encryption Standard (AES-256 = 256-bit encryption) |
    | `RTO` | Recovery Time Objective (max downtime allowed) |
    | `RPO` | Recovery Point Objective (max data loss allowed) |
    | `NAS` | Network Attached Storage |
    | `VTL` | Virtual Tape Library |
    | `LTO` | Linear Tape-Open (tape format) |
    | `PB` | Petabyte (1,000 TB) |

## 50 Questions

Answer first, then tap the question to check.

??? question "Q1. What type of storage is Amazon S3?"

    Object storage. Files stored as objects with key, data, and metadata. Unlimited storage. Objects up to 50 TB each. Globally unique bucket names. 99.999999999% (11 nines) durability — stored across 3+ AZs automatically.

??? question "Q2. Maximum size of a single S3 object?"

    50 TB (was 5 TB until 2025). Files > 5 GB must use Multipart Upload (parallel parts).

??? question "Q3. S3 durability?"

    99.999999999% (11 nines). Store 10 million objects, expect to lose 1 in 10,000 years. Automatically stores across minimum 3 AZs within the region.

??? question "Q4. Most cost-effective for data rarely accessed with 12-hour retrieval?"

    S3 Glacier Deep Archive. $0.00099/GB/month. 180-day minimum retention.

??? question "Q5. Which S3 class for unknown or changing access patterns?"

    S3 Intelligent-Tiering — auto-moves objects between tiers. Small monthly monitoring fee. Access object → moves back to frequent tier.

??? question "Q6. Minimum storage duration for S3 Glacier Deep Archive?"

    180 days. Delete before 180 days = still charged for 180.

??? question "Q7. Which S3 class stores data in ONLY ONE Availability Zone?"

    S3 One Zone-IA. Cheaper but data permanently LOST if that AZ fails. Use only for recreatable data (thumbnails, processed outputs).

??? question "Q8. What is an S3 bucket?"

    Container for storing objects. Names must be GLOBALLY UNIQUE across all AWS.

    - **URL:** https://[bucket-name].s3.amazonaws.com/[key]

??? question "Q9. How to automatically move S3 objects between classes over time?"

    S3 Lifecycle Rules — define policies to transition or expire objects.

    - **Example:** Standard → Standard-IA (day 30) → Glacier (day 90) → Delete (day 365)

??? question "Q10. Store compliance archives for 7 years, rarely accessed?"

    S3 Glacier Deep Archive. Most cost-effective. 12-hour retrieval fine for audit.

??? question "Q11. What is Amazon EBS?"

    Elastic Block Store — persistent block storage volumes for EC2. Like a virtual hard drive. Network-attached (not physically attached). Persists when EC2 stops. Must be in same AZ as EC2 instance.

??? question "Q12. How many EC2 instances can an EBS volume attach to?"

    ONE (standard volumes). io2 Multi-Attach allows up to 16 in same AZ. Like a SAN LUN — one host maps to one LUN (normally).

??? question "Q13. What happens to EBS data when EC2 terminates?"

    - **Root EBS volume:** deleted by default.
    - **Additional volumes:** persist by default.
    - **STOPPED (not terminated):** all EBS data intact.

??? question "Q14. What is an EBS Snapshot?"

    Point-in-time backup stored in S3. Incremental (only changed blocks).

    - **Use to:** restore in same AZ, create in different AZ, copy cross-region.

??? question "Q15. Difference between EBS and Instance Store?"

    - **EBS:** persistent — survives stop/terminate (network-attached).
    - **Instance Store:** temporary — LOST when stopped/terminated/fails.
    - **Instance Store:** physically attached NVMe, much faster than EBS.

??? question "Q16. Which storage is fastest and physically attached?"

    Instance Store — directly attached NVMe SSD.

    - **NVMe:** Non-Volatile Memory Express (fastest SSD interface).
    - **Speed order:** Instance Store > EBS gp3 > EFS > S3

??? question "Q17. What is Amazon EFS?"

    Elastic File System — managed NFS that multiple EC2 instances can mount SIMULTANEOUSLY. Auto-scales. Linux only.

    - **For Windows shared files:** use FSx for Windows File Server.

??? question "Q18. How does EFS differ from EBS?"

    - **EFS:** shared across MULTIPLE instances and AZs. Auto-scales. NFS.
    - **EBS:** attached to SINGLE instance. Manual sizing. Block storage.
    - **Use EFS:** shared content management, web farm (100 servers same files).
    - **Use EBS:** database volumes, OS boot drives.

??? question "Q19. Shared filesystem for 100 Linux EC2 instances simultaneously?"

    Amazon EFS — designed for shared access across many instances.

??? question "Q20. What is AWS Storage Gateway?"

    Hybrid cloud storage — connects on-premises environments to AWS. Apps see local interface; data actually stored in S3/Glacier.

    - **Types:** File Gateway (NFS/SMB→S3), Volume (iSCSI→S3), Tape (VTL→Glacier)

??? question "Q21. Which Storage Gateway type presents NFS/SMB interface to S3?"

    File Gateway — apps write to NFS/SMB share, data goes to S3.

??? question "Q22. Which Storage Gateway type presents iSCSI block storage?"

    Volume Gateway. iSCSI = Internet Small Computer Systems Interface (block storage over IP/TCP — like SAN but over Ethernet).

??? question "Q23. Which Storage Gateway type replaces tape libraries?"

    Tape Gateway — VTL (Virtual Tape Library) backed by S3/Glacier. Same backup software (NetBackup/TSM) unchanged. No physical tapes.

??? question "Q24. When is moving disks better than an internet transfer?"

    When data is too large (>10TB generally) or bandwidth is insufficient.

    - **1 PB over 100 Mbps internet:** about 3 years. At 10 Gbps = about 10 days.
    - **New customers:** AWS Data Transfer Terminal. Snowball Edge is for existing customers only.

??? question "Q25. What happened to the AWS Snow Family?"

    Snowmobile (the truck) and Snowcone are gone. Snowball Edge only for existing customers. Old practice exams still ask for them. The exam guide no longer lists them.

??? question "Q26. Best FSx for Windows SMB file shares?"

    Amazon FSx for Windows File Server — fully managed, AD integration, DFS namespaces, SMB protocol. AD = Active Directory.

??? question "Q27. Which FSx is relevant to NetApp ONTAP users?"

    Amazon FSx for NetApp ONTAP — same SVM, NFS/CIFS/iSCSI, SnapMirror. Migrate NetApp workloads to AWS with no application changes.

??? question "Q28. Which S3 feature protects against accidental deletion?"

    S3 Versioning — keeps multiple versions. Delete adds a delete marker (versions still exist). Remove marker = file restored.

??? question "Q29. Replicate S3 data to another region for DR?"

    S3 Cross-Region Replication (CRR). Requires versioning on both buckets.

    - **SRR:** Same-Region Replication (for log aggregation, test sync).

??? question "Q30. What is an S3 presigned URL?"

    Time-limited URL granting temporary access to private S3 object. No AWS credentials needed. Configurable expiry (seconds to days).

??? question "Q31. Best EBS type for high-performance databases needing high IOPS?"

    io2 (Provisioned IOPS SSD) — up to 256,000 IOPS. For SAP HANA, Oracle, SQL Server.

??? question "Q32. Best EBS type for general purpose at lowest cost?"

    gp3 (General Purpose SSD) — 3,000 baseline IOPS, $0.08/GB. Replaced gp2 as default. IOPS independent of volume size.

??? question "Q33. Can EBS volumes be in a different AZ than EC2?"

    NO. Must be in same AZ. To move: take snapshot, create volume from snapshot in target AZ.

??? question "Q34. How to move EBS volume to a different AZ?"

    Snapshot the volume → create new volume from snapshot in target AZ → attach to EC2 in that AZ. Cannot directly "move" a volume.

??? question "Q35. Which S3 encryption uses AWS-managed keys requiring no customer work?"

    SSE-S3 — AWS manages keys entirely. AES-256. Free. No audit trail.

??? question "Q36. Which S3 encryption lets you use KMS for key control?"

    SSE-KMS — you control key policies, can audit all key usage via CloudTrail. Better for compliance requiring separation of duties.

??? question "Q37. S3 Standard-IA minimum storage duration?"

    30 days. Delete before 30 days = still charged for 30.

??? question "Q38. S3 Glacier Instant Retrieval minimum storage duration?"

    90 days. Millisecond retrieval (vs minutes-hours for Flexible).

??? question "Q39. Host a static website (HTML/CSS/JS) with no servers?"

    Amazon S3 static website hosting. Extremely cheap. No EC2 needed. Add CloudFront for HTTPS and custom domain.

??? question "Q40. Difference between S3 Standard and S3 Standard-IA?"

    - **Standard:** $0.023/GB, no retrieval fee, for frequent daily access.
    - **Standard-IA:** $0.0125/GB + retrieval fee, for monthly/occasional access.

??? question "Q41. Migrating 50TB with a very slow internet connection?"

    AWS Data Transfer Terminal — take your disks to an AWS location and upload there.

    - **Old answer in practice exams:** Snowball Edge (closed to new customers).

??? question "Q42. Which storage auto-grows and shrinks based on usage?"

    Amazon EFS — no pre-provisioning. Start at 0 GB. Pay per GB used.

??? question "Q43. Can S3 bucket names be reused after deletion?"

    YES — name becomes globally available again. Security risk: old URLs could serve attacker's content if they register the name.

??? question "Q44. What is S3 Object Lock?"

    Prevents deletion/overwriting for set time — WORM compliance.

    - **Governance Mode:** privileged users can override.
    - **Compliance Mode:** NOBODY can delete (not even root!) during retention.
    - **WORM:** Write Once Read Many. Use for SEC, FINRA, HIPAA compliance.

??? question "Q45. Extend on-premises NAS to AWS while maintaining local access?"

    AWS Storage Gateway File Gateway — local NFS/SMB interface backed by S3.

    - **NAS:** Network Attached Storage (Isilon/PowerScale, NetApp, etc.)

??? question "Q46. What happens to Instance Store data if host fails?"

    Data is PERMANENTLY LOST. Instance Store has zero durability guarantees.

    - **Good for:** temporary cache, scratch space, swap files.

??? question "Q47. Company has 2PB to migrate. Internet would take years?"

    Direct Connect + AWS DataSync. 2PB at 10 Gbps = about 19 days.

    - **Old answer in practice exams:** Snowmobile (AWS no longer offers it).

??? question "Q48. Best S3 class for frequently accessed data with highest performance?"

    S3 Standard. 99.99% availability, no retrieval fee, no minimum duration.

??? question "Q49. What is S3 Transfer Acceleration?"

    Uses CloudFront edge locations to speed up S3 uploads worldwide. Upload to mybucket.s3-accelerate.amazonaws.com instead of s3.amazonaws.com.

??? question "Q50. DR scenario with RTO of 12 hours, data accessed less than once/year?"

    S3 Glacier Deep Archive — 12-hour retrieval matches 12-hour RTO. Cheapest option. 180-day minimum retention.

    - **RTO:** Recovery Time Objective (max acceptable downtime).
    - **RPO:** Recovery Point Objective (max acceptable data loss).

## Next

- [Day 5: Databases](day-05.md)
- [The whole plan](index.md)
