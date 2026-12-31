---
tags:
  - azure
  - certifications
description: "Azure exam tracking: domains of AZ-900, AZ-104, AZ-305, AZ-700 and SC-500, exam time, retake and renewal rules, and a log for results."
---
# Azure Exam Tracking

<div class="kb-summary">
Domains, rules and renewal for the main Azure exams, plus a place for your own results.

*Applies to: Azure certifications, checked on 2026-12-31*
</div>

## Exams

| Exam | Level | Time |
|---|---|---|
| AZ-900 Fundamentals | Fundamentals | 45 min |
| AZ-104 Administrator | Associate | 100 min, or 120 with labs |
| AZ-700 Network Engineer | Associate | 100 min, or 120 with labs |
| SC-500 Cloud and AI Security | Associate | 100 min, or 120 with labs |
| AZ-305 Solutions Architect | Expert | 100 min, or 120 with labs |

Most exams have 40 to 60 questions. **You need 700 points.** That is a scaled score, not 70% of the questions. The price depends on your country, and the exam page shows it.

## What each exam asks

| AZ-900 | Share |
|---|---|
| Cloud concepts | 25–30% |
| Architecture and services | 35–40% |
| Management and governance | 30–35% |

| AZ-104 | Share |
|---|---|
| Identities and governance | 20–25% |
| Storage | 15–20% |
| Compute | 20–25% |
| Virtual networking | 15–20% |
| Monitor and maintain | 10–15% |

| AZ-305 | Share |
|---|---|
| Identity, governance, monitoring | 25–30% |
| Data storage | 20–25% |
| Business continuity | 15–20% |
| Infrastructure | 30–35% |

| AZ-700 | Share |
|---|---|
| Core networking | 25–30% |
| Connectivity | 20–25% |
| Application delivery | 15–20% |
| Private access | 10–15% |
| Network security | 15–20% |

| SC-500 | Share |
|---|---|
| Identity | 20–25% |
| Storage, databases, networking | 25–30% |
| Compute | 20–25% |
| Security posture | 20–25% |

## After the exam

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
e: "Exam"
f: "Failed: wait 24 h,\nlater 14 days each time"
p: "Passed: valid\nfor 1 year"
r: "Free online test in\nthe last 6 months"
n: "1 year more"
e -> f
f -> e: "pay again"
e -> p -> r -> n
```

- **At most five attempts in 12 months** for the same exam.
- **Fundamentals certificates don't expire.** Associate, expert and specialty ones do.
- **The renewal test is free.** You do it at home, and you can repeat it. After the end date you must take the full exam again.

## My results

| Date | Exam | Score | Result | Notes |
|---|---|---|---|---|
| | | | | |

Before you book:

- [ ] The exam code is still current
- [ ] The study guide is read, with its change log
- [ ] The free practice assessment is above 80% twice

Sources: [exam time](https://learn.microsoft.com/en-us/credentials/support/exam-duration-exam-experience), [retake rules](https://learn.microsoft.com/en-us/credentials/support/retake-policy), [renewal](https://learn.microsoft.com/en-us/credentials/certifications/renew-your-microsoft-certification), [retired exams](https://learn.microsoft.com/en-us/credentials/support/retired-certification-exams).
