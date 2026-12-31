---
tags:
  - certifications
  - vmware
description: "VMware exam tracking: the five VCP exams for version 9 with codes, time and passing score, what the VCF exam asks, and a log for results."
---
# VMware Exam Tracking

<div class="kb-summary">
All five VCP exams for version 9, what they ask, and a place for your own results.

*Applies to: VMware certifications for VCF and vSphere Foundation 9.0, checked on 2026-12-31*
</div>

## Exams

| Exam | Code | Certificate |
|---|---|---|
| Cloud Foundation 9.0 Administrator | 2V0-17.25 | VCP-VCF Administrator |
| Cloud Foundation 9.0 Architect | 2V0-13.25 | VCP-VCF Architect |
| Cloud Foundation 9.0 Support | 2V0-15.25 | VCP-VCF Support |
| vSphere Foundation 9.0 Administrator | 2V0-16.25 | VCP-VVF Administrator |
| vSphere Foundation 9.0 Support | 2V0-18.25 | VCP-VVF Support |

All five have **60 questions and 135 minutes**. You need **300 points**. That is a scaled score, so it doesn't tell you how many answers must be right. You book at Pearson VUE.

**Advanced exams (VCAP)** have the same time and number of questions:

| Exam | Code |
|---|---|
| Advanced VCF 9 Architect | 3V0-12.26 |
| Advanced VCF 9 Support | 3V0-13.26 |
| Advanced VCF 9 Networking | 3V0-25.25 |

There are more of them. We list only those with an official guide that we could read.

## What the VCF Administrator exam asks

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Section 2: basics\nvCenter, ESX, storage,\nnetworks, Kubernetes"
b: "Section 4: VCF\ndeploy, manage,\noperate, automate"
c: "Sections 1, 3 and 5:\nno questions"
a -> b
b -> c
```

| Part | Topics |
|---|---|
| 2.1–2.2 | Private cloud, vCenter, ESX, clusters, VMs |
| 2.3 | Storage, vSAN ESA and OSA, storage policies |
| 2.4 | Networks: segments, gateways, services |
| 2.5 | Supervisor and vSphere Kubernetes Service |
| 4.1 | Deploy VCF and workload domains |
| 4.2 | Identity, licences, certificates, passwords, updates, import a vCenter |
| 4.3 | VCF Operations: dashboards, alerts, logs, reports |
| 4.4 | VCF Automation: regions, organisations, policies |

The Support exam asks only section 5, troubleshooting.

## Rules

- **Experience:** Broadcom suggests one year in IT and six months with VCF for the Administrator exam.
- **Courses:** the guide *recommends* two courses. Training sites say that no course is required since May 2024. Check this for your exam before you book.

## My results

| Date | Exam | Score | Result | Notes |
|---|---|---|---|---|
| | | | | |

Before you book:

- [ ] The exam code is on the Pearson VUE site
- [ ] The exam guide is read, each line
- [ ] You did every "deploy" and "configure" topic once in a lab

Sources: [Administrator](https://docs.broadcom.com/doc/vmware-cloud-foundation-administrator-exam-guide), [Architect](https://docs.broadcom.com/doc/vmware-cloud-foundation-architect-exam-guide), [Support](https://docs.broadcom.com/doc/vmware-cloud-foundation-support-exam-guide), [vSphere Foundation Administrator](https://docs.broadcom.com/doc/vmware-vsphere-foundation-administrator-exam-guide), [vSphere Foundation Support](https://docs.broadcom.com/doc/vmware-vsphere-foundation-support-exam-guide), [Advanced Architect](https://docs.broadcom.com/doc/vcap-architect-exam-guide), [Advanced Support](https://docs.broadcom.com/doc/vcap-support-exam-guide), [Advanced Networking](https://docs.broadcom.com/doc/vcap-networking-exam-guide).
