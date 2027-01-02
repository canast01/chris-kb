---
tags:
  - aws
  - certifications
description: "The last four days before the AWS Cloud Practitioner exam: practice exams, numbers to know, services that are easy to mix up, and exam day."
---
# CLF-C02 Days 11 to 14 — Practice Exams and Exam Day

<div class="kb-summary">
Practice exams, the numbers to know, what is easy to mix up, and the exam itself.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## Days 11 to 13: Practice Exams

One full practice exam each day. AWS has a free one on [Skill Builder](https://skillbuilder.aws/).

1. Set a timer for 90 minutes. No notes.
2. Read each question twice. Mark the ones you aren't sure about, and come back.
3. Afterwards, write down for each wrong answer: why, and what is right.
4. Repeat the days that were weak:

| Weak in | Repeat |
|---|---|
| Cloud concepts | [Day 1](day-01.md), [Day 9](day-09.md) |
| Security | [Day 2](day-02.md), [Day 7](day-07.md) |
| Technology | [3](day-03.md), [4](day-04.md), [5](day-05.md), [6](day-06.md), [10](day-10.md) |
| Billing | [Day 8](day-08.md) |

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
s: "Your result?" {shape: diamond}
g: "80% or more"
m: "70 to 79%"
w: "Below 70%"
x: "Take the exam"
r: "Repeat weak days,\ntry again"
l: "Move the exam\na few days"
s -> g -> x
s -> m -> r
s -> w -> l
```

You can move the exam up to 24 hours before it starts.

## Numbers to Know

| What | Number |
|---|---|
| Lambda, longest run | 15 minutes |
| Lambda, free each month | 1 million requests |
| SQS keeps messages | Up to 14 days |
| RDS automatic backups | 1 to 35 days |
| Read replicas, Aurora | Up to 15 |
| S3 Standard-IA, keep at least | 30 days |
| S3 Glacier Deep Archive, keep at least | 180 days |
| Reserved Instances save | Up to 72% |
| Spot saves | Up to 90% |
| Free credits for a new account | Up to $200, 6 months |
| Business Support+ | From $29 a month for each account |
| Enterprise Support | From $5,000 a month |

## Easy to Mix Up

**Servers and code**

| Service | In a few words |
|---|---|
| EC2 | Full control, you update it |
| Lambda | Code on an event, up to 15 minutes |
| Fargate | Containers without servers to manage |
| Elastic Beanstalk | Upload code, AWS does the rest |
| Lightsail | Simple, with a fixed price |

**Storage**

| Service | In a few words |
|---|---|
| S3 | Files, no limit, over the internet |
| EBS | A disk for one server, in the same AZ |
| EFS | A shared folder for many Linux servers |
| Instance store | Fastest, but lost when the server stops |
| Storage Gateway | Connects your data center to S3 |

**Databases**

| Service | In a few words |
|---|---|
| RDS | Tables and SQL |
| Aurora | The same, made by AWS, faster |
| DynamoDB | NoSQL, milliseconds at any size |
| Redshift | Reports on lots of data |
| ElastiCache | Keeps answers in memory |

**Security**

| Service | In a few words |
|---|---|
| GuardDuty | Finds attacks |
| Inspector | Finds weak spots in software |
| Macie | Finds personal data in S3 |
| Config | History of settings |
| Security Hub | All findings in one place |
| CloudTrail | Who did what |
| CloudWatch | How it's running |

**Security group or NACL?** A security group protects a server, allows only, and answers come back by themselves. A NACL protects a subnet, can deny, and needs rules in both directions.

**The same everywhere:** IAM, Route 53 and CloudFront are global. EC2, RDS, VPC and Lambda belong to one Region.

## Day 14: Exam Day

- Read only this page. Nothing new today
- Bring the ID that AWS asks for. **The name must match** your booking
- At home: test your computer and camera the day before, and clear the desk
- First remove the answers that are clearly wrong
- Look for the key word: *cheapest*, *least work*, *fastest*, *most available*
- **Answer everything.** A wrong answer costs nothing

## See also

- [The whole plan](index.md)
- [Weak areas](../weak-areas/index.md)
