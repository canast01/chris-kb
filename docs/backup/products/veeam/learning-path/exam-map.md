---
tags:
  - veeam
  - learning
  - certification
description: "Prepare for the Veeam VMCE+ v13 exam: format, passing score, required courses, and a page in this knowledge base for each exam objective."
---
# Veeam — VMCE+ v13 Exam Map

<div class="kb-summary">
Each objective of the VMCE+ v13 exam, and the page to read for it.

*Applies to: VMCE+ v13 (Veeam Data Platform 13)*
</div>

```d2
direction: right
a: "Fundamentals\n14 %"
b: "Deploy and\nsecure 20 %"
c: "Protect and\nmaintain 26 %"
d: "Recover\n15 %"
e: "Monitor\n13 %"
f: "Orchestrate\n10 %"
a -> b -> c -> d -> e -> f
```

!!! note "What was checked"
    The facts come from Veeam's guides, read in December 2026. **Nothing was run on a real Veeam server.** Each section links to its source. Try everything on a test system first.

## The Exam

| | |
|---|---|
| Questions | 100, multiple choice. All count |
| Time | 150 minutes, and 30 more if English isn't your local language |
| Passing score | 724, on a scale from 300 to 900 |
| Language | English (US) |
| Where | Pearson test center, or online |
| Experience | At least 2 years with Veeam |
| Expires | Never |

**You must finish three courses first:**

1. Veeam Backup & Replication: Configure, Manage and Recover
2. Veeam Data Platform: Scale, Automate, Secure
3. Veeam Data Platform: Monitor, Manage, Analyze

**If you fail:** wait 24 hours after the first try, 14 days after tries 2 to 4, and 12 months after try 5.

Source: Veeam's *VMCE+ v13 Exam Specification*, dated May 20, 2026. Check Veeam's website for a newer one before you book.

## Fundamentals, Strategy and Design (14 %)

| Objective | Read |
|---|---|
| RPO, RTO, transport modes, ports, permissions | [How It Works](../architecture/how-it-works/index.md), [Ports](../architecture/ports.md), [Access Control](../security/access-control/index.md) |
| Business goals and what to protect | [Design Standards](../architecture/design-standards/index.md) |
| Design a solution | [Design Standards](../architecture/design-standards/index.md), [Integrations](../architecture/integrations/index.md) |

## Deployment, Configuration and Security (20 %)

| Objective | Read |
|---|---|
| Hardened backup infrastructure | [Hardening](../security/hardening/index.md), [Hardened repository](../architecture/design-standards/index.md#hardened-repository) |
| Deploy the parts | [Initial Deployment](../deploy/index.md) |
| First security settings | [Authentication](../security/authentication/index.md), [Encryption](../security/encryption/index.md), [Malware Detection](../security/malware-detection/index.md) |
| First system settings | [Initial Deployment](../deploy/index.md) |
| Secure and reliable infrastructure | [Design Standards](../architecture/design-standards/index.md), [Hardening](../security/hardening/index.md) |

## Data Protection and Maintenance (26 %)

| Objective | Read |
|---|---|
| VM backup and replication jobs | [Backup Methods and Job Settings](../operations/backup-methods/index.md), [Procedures](../operations/procedures/index.md) |
| NAS data and offsite copies | [File shares](../operations/other-workloads/index.md#file-shares-and-object-storage), [Copy modes](../operations/backup-methods/index.md#backup-copy-modes) |
| Physical, cloud machines, plug-ins | [NAS, Agents and Plug-ins](../operations/other-workloads/index.md) |
| Plan and maintain the infrastructure | [Health Checks](../operations/health-checks/index.md), [Procedures](../operations/procedures/index.md) |
| Maintain the platform | [Install and Upgrade](../operations/install-upgrade/index.md) |

## Recovery and Verification (15 %)

| Objective | Read |
|---|---|
| Restore, and check the result | [Backup and Restore](../operations/backup-restore/index.md) |
| Application items with Veeam Explorer | [Databases and applications](../operations/backup-restore/index.md#databases-and-applications) |
| SureBackup | [Prove it: SureBackup](../operations/backup-restore/index.md#prove-it-surebackup) |

## Analytics, Monitoring and Observability (13 %)

| Objective | Read |
|---|---|
| Watch and fix common tasks | [Morning Health Check](../operations/morning-health-check/index.md), [Common Issues](../troubleshooting/common-issues/index.md) |
| Health and automatic fixes | [Automatic fixes](../operations/veeam-one/index.md#automatic-fixes) |
| Reports | [Reports](../operations/veeam-one/index.md#reports) |
| Dashboards and alarms | [Alarms](../operations/veeam-one/index.md#alarms), [Dashboards](../operations/veeam-one/index.md#dashboards) |

## Orchestration and Disaster Recovery (10 %)

| Objective | Read |
|---|---|
| Configure Recovery Orchestrator | [The parts](../operations/recovery-orchestrator/index.md#the-parts) |
| Make and run recovery plans | [Run a plan](../operations/recovery-orchestrator/index.md#run-a-plan) |
| Orchestrator reports | [Reports](../operations/recovery-orchestrator/index.md#reports) |
| DataLabs | [Test in a DataLab](../operations/recovery-orchestrator/index.md#test-in-a-datalab) |

The parts add up to 98 %. That's how they are in Veeam's own document.

## What This Map Doesn't Do

These pages explain the topics. They don't replace the courses or real practice, and they contain no exam questions. Before the exam, do each task once on a test system.

## See also

- [Learning Path](index.md)
- [Veeam documentation](https://helpcenter.veeam.com/)
