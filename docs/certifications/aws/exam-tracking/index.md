---
tags:
  - aws
  - certifications
description: "AWS exam tracking: all current exam codes with price and time, booking and retake rules, renewal, and a log for your own results."
---
# AWS Exam Tracking

<div class="kb-summary">
All AWS exams with price, time and rules, plus a place for your own results.

*Applies to: AWS certifications, checked on 2026-12-31*
</div>

## Exams

| Level | Exam | Code | Price (USD) | Time | Questions |
|---|---|---|---|---|---|
| Business | AI Business Strategist (beta) | AIB-C01 | 50, later 100 | 170 min | 85 |
| Foundational | Cloud Practitioner | CLF-C02 | 100 | 90 min | 65 |
| Foundational | AI Practitioner | AIF-C01 | 100 | 90 min | 65 |
| Associate | Solutions Architect | SAA-C03 | 150 | 130 min | 65 |
| Associate | Developer | DVA-C02, **C03 is coming** | 150 | 130 min | 65 |
| Associate | CloudOps Engineer | SOA-C03 | 150 | 130 min | 65 |
| Associate | Data Engineer | DEA-C01 | 150 | 130 min | 65 |
| Associate | Machine Learning Engineer | MLA-C01, **C02 is coming** | 150 | 130 min | 65 |
| Professional | Solutions Architect | SAP-C02, **C03 is coming** | 300 | 180 min | 75 |
| Professional | DevOps Engineer | DOP-C02 | 300 | 180 min | 75 |
| Professional | Generative AI Developer | AIP-C01 | 300 | 180 min | 75 |
| Specialty | Security | SCS-C03 | 300 | 170 min | 65 |
| Specialty | Advanced Networking | ANS-C01, **last day 2026-12-31** | 300 | 170 min | 65 |

Prices are without tax. In some countries you pay in local money.

## From booking to result

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
b: "Book\nat Pearson VUE"
c: "More than 24 h before:\nmove it, 2 times at most"
e: "Exam"
r: "Result within\n5 business days"
p: "Passed:\nvalid for 3 years"
f: "Failed:\nwait 14 days, pay again"
b -> c -> e -> r
r -> p
r -> f
```

## Rules

- **Test centre or at home.** At home you need a quiet room and a webcam.
- **Cancel** more than 24 hours before, and you get the fee back.
- **No limit on attempts.** After you pass, you can't take the same exam again for two years.
- **50% off:** after you pass, your certification account has a voucher for the next exam.

## Keep the certificate

| Certificate | Ways to renew for 3 years |
|---|---|
| Cloud Practitioner | The free game *Cloud Quest: Recertify*, the same exam, or any Associate or Professional exam |
| AI Practitioner | The same exam, Machine Learning Engineer Associate or Generative AI Developer Professional |
| Others | See the AWS table. It differs for each exam |

You can also extend it by **one** year with learning tasks in Skill Builder. For this you need a paid subscription. **Do it while the certificate is still active.**

## My results

| Date | Exam | Score | Result | Notes |
|---|---|---|---|---|
| | | | | |

Before you book:

- [ ] The exam code is still current
- [ ] The exam guide is read, with its list of services
- [ ] Two practice exams in a row are above 80%

Sources: [exams](https://aws.amazon.com/certification/exams/), [before testing](https://aws.amazon.com/certification/policies/before-testing/), [after testing](https://aws.amazon.com/certification/policies/after-testing/), [renewal](https://aws.amazon.com/certification/recertification/), [all exam guides](https://docs.aws.amazon.com/aws-certification/latest/examguides/aws-certification-exam-guides.html).
