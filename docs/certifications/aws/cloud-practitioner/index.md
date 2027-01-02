---
tags:
  - aws
  - certifications
description: "A 14-day study plan for the AWS Cloud Practitioner exam CLF-C02: short notes and 50 questions a day, then practice exams."
---
# AWS Cloud Practitioner CLF-C02 — 14-Day Study Plan

<div class="kb-summary">
Ten days of short notes with 50 questions each, then practice exams and the exam.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## The Plan

About 3 hours a day. Read **Learn First**, then answer the 50 questions.

| Day | Topic |
|---|---|
| 1 | [Cloud Concepts and Global Infrastructure](day-01.md) |
| 2 | [Shared Responsibility and IAM](day-02.md) |
| 3 | [Compute](day-03.md) |
| 4 | [Storage](day-04.md) |
| 5 | [Databases](day-05.md) |
| 6 | [Networking](day-06.md) |
| 7 | [Security Services](day-07.md) |
| 8 | [Management and Pricing](day-08.md) |
| 9 | [Migration and Architecture](day-09.md) |
| 10 | [More Services and Review](day-10.md) |
| 11–14 | [Practice exams and exam day](final-days.md) |

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Days 1 to 10\nlearn, 50 questions a day"
b: "Days 11 to 13\npractice exams"
c: "80% or more?" {shape: diamond}
e: "Day 14: exam"
r: "Repeat your\nweak days"
a -> b -> c
c -> e: "yes"
c -> r: "no"
r -> b
```

## The Exam

| | |
|---|---|
| Code | CLF-C02 |
| Questions | 65. Only 50 count, but you don't know which |
| Time | 90 minutes |
| To pass | 700 of 1,000 points |
| Type | One right answer, or several |
| Price | $100 |
| Wrong answers | Cost nothing, so **answer every question** |
| Book it | [AWS Certification](https://aws.amazon.com/certification/certified-cloud-practitioner/) |

| Part | Share | Days |
|---|---|---|
| Cloud concepts | 24% | 1, 9 |
| Security and compliance | 30% | 2, 7 |
| Technology and services | 34% | 3, 4, 5, 6, 10 |
| Billing, pricing and support | 12% | 8 |

!!! note "AWS changes things"
    Limits, prices and support plans were compared with the AWS documents on December 31, 2026. Before you book, look at the [exam guide](https://docs.aws.amazon.com/aws-certification/latest/cloud-practitioner-02/cloud-practitioner-02.html). Older practice exams still ask about services that ended, such as Snowmobile.

## See also

- [Weak areas: pairs that are easy to mix up](../weak-areas/index.md)
- [Which service fits which question](../practice-notes/index.md)
- [Exam tracking](../exam-tracking/index.md)
