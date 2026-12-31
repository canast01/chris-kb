---
tags:
  - azure
  - certifications
description: "Azure certifications: which exam to take first, which exams ended in 2026, and pages for planning, notes and weak areas."
---
# Azure Certification

<div class="kb-summary">
Pick an Azure exam, plan it, and practise the parts that people get wrong.

*Applies to: Azure certifications, checked on 2026-12-31*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="exam-tracking/">
  <strong>Exam Tracking</strong>
  <span>Exams, domains, rules and your own results.</span>
</a>

<a class="kb-card" href="review-plan/">
  <strong>Review Plan</strong>
  <span>Eight weeks to AZ-104.</span>
</a>

<a class="kb-card" href="practice-notes/">
  <strong>Practice Notes</strong>
  <span>Roles, policy and which service fits.</span>
</a>

<a class="kb-card" href="weak-areas/">
  <strong>Weak Areas</strong>
  <span>Pairs that are easy to mix up.</span>
</a>

<a class="kb-card" href="services/">
  <strong>Services</strong>
  <span>Short facts for each service.</span>
</a>

</div>

## Where to start

| You | Exam |
|---|---|
| New to Azure | AZ-900 Fundamentals |
| Run Azure every day | AZ-104 Administrator |
| Design solutions | AZ-305 Architect. **You need AZ-104 first** |
| Work on networks | AZ-700 Network Engineer |
| Work on security | SC-500 Cloud and AI Security |

You can skip AZ-900. No other exam requires it.

## Exams that ended

| Exam | Last day | Now |
|---|---|---|
| AZ-500 Security Engineer | August 31, 2026 | SC-500 |
| AZ-800 and AZ-801 Windows Server Hybrid | September 30, 2026 | See the Microsoft list |
| AZ-204 Developer | July 31, 2026 | See the Microsoft list |
| AI-900 and AI-102 | June 30, 2026 | [AI-901 and AI-103](../ai/index.md) |
| **AZ-400 DevOps Engineer** | **Ends February 1, 2027** | See the Microsoft list |

## Look around in a test subscription

```bash
az login
az vm list --output table
az network vnet list --output table
az storage account list --output table
```

These commands only read. They change nothing.

Sources: [retired exams](https://learn.microsoft.com/en-us/credentials/support/retired-certification-exams), [AZ-305](https://learn.microsoft.com/en-us/credentials/certifications/azure-solutions-architect/), [SC-500](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/sc-500).
