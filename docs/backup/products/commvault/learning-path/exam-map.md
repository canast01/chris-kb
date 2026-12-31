---
tags:
  - commvault
  - learning
  - certification
description: "The four Commvault Cloud certification levels, the courses in the Readiverse catalog, and a page in this knowledge base for each topic."
---
# Commvault — Certification Map

<div class="kb-summary">
The Commvault certifications, the courses, and the page to read for each topic.

*Applies to: Commvault 11.44 LTS*
</div>

```d2
direction: right
a: "Practitioner"
b: "Specialist"
c: "Professional"
d: "Expert"
a -> b -> c -> d
```

!!! note "What was checked"
    The levels and courses come from Commvault's public pages, read in December 2026. The course portal needs a sign-in, so **we couldn't see the courses or the exams**.

## The Four Levels

| Level | What Commvault says it covers |
|---|---|
| **Commvault Cloud Practitioner** | The platform, and the basics of cyber resilience |
| **Commvault Cloud Specialist** | More about daily work, workloads and security |
| **Commvault Cloud Professional** | Recovery and workloads in depth, with Cloud Rewind or Cleanroom Recovery |
| **Commvault Cloud Expert** | Cloud engineering, advanced features, Cloud Rewind and Cleanroom Recovery |

You earn a level with courses, labs and tests. **Start with the course *Commvault Cloud Administrator*.**

!!! warning "Commvault publishes no list of exam topics"
    We found no public list of topics, number of questions, pass mark or price. So this map follows the **courses**. Sign in to `readiverse.commvault.com`, and check what your exam needs before you book.

**You have an older certificate?** It stays valid until its Commvault release retires. It doesn't count as a step into the new levels.

Source: [Commvault's blog](https://www.commvault.com/blogs/introducing-new-readiverse-courses-and-certification-programs), [The new levels](https://community.commvault.com/readiverse-academy-60/new-readiverse-academy-certification-tiers-are-here-11844), read on December 31, 2026

## Commvault Cloud Administrator

The first course. Commvault's badge page names architecture, components, backup and restore, security and compliance, monitoring and reports, and access management. **Rows with a star are our additions,** because the other topics need them.

| Topic | Read |
|---|---|
| Architecture and components | [How It Works](../architecture/how-it-works/index.md), [Ports](../architecture/ports.md) |
| Install and set up * | [Deploy](../deploy/index.md) |
| Plans, schedules and retention * | [Plans](../operations/plans/index.md) |
| Backup and restore | [Backup and Restore](../operations/backup-restore/index.md) |
| Security and compliance | [Hardening](../security/hardening/index.md), [Encryption](../security/encryption/index.md) |
| Users and rights | [Access Control](../security/access-control/index.md), [Authentication](../security/authentication/index.md) |
| Reports and monitoring | [Health Checks](../operations/health-checks/index.md), [SLA](../operations/plans/index.md#does-the-sla-tell-the-truth) |

Source: [Badge page](https://www.credly.com/org/commvault/badge/commvault-cloud-administrator-2026)

## Cyber Resilience

| Course | Read |
|---|---|
| Cyber Resilience - 2026 | [Cyber Resilience](../security/cyber-resilience/index.md) |
| Core Security | [Hardening](../security/hardening/index.md), [Access Control](../security/access-control/index.md) |
| Threat Scan | [Threat Scan](../security/cyber-resilience/index.md#threat-scan) |
| Cleanroom Recovery | [Cleanroom Recovery](../security/cyber-resilience/index.md#cleanroom-recovery) |
| Auto Recovery | [Auto Recovery](../security/cyber-resilience/index.md#auto-recovery) |
| Cloud Rewind | [Cloud Rewind](../security/cyber-resilience/index.md#cloud-rewind), a short overview |
| Risk Analysis | [Risk Analysis](../security/cyber-resilience/index.md#risk-analysis), a short overview |

## Workloads

| Course | Read |
|---|---|
| VMware | [VMware](../architecture/how-it-works/index.md#vmware), [Restore a machine](../operations/backup-restore/index.md#restore-a-vmware-machine) |
| Microsoft SQL | [SQL Server](../operations/workloads/index.md#sql-server) |
| Oracle | [Oracle](../operations/workloads/index.md#oracle) |
| Kubernetes | [Kubernetes](../operations/workloads/index.md#kubernetes) |
| Microsoft 365 | [Microsoft 365](../operations/workloads/index.md#microsoft-365) |
| Active Directory and Entra ID | [Active Directory](../operations/workloads/index.md#active-directory), [Entra ID](../operations/workloads/index.md#entra-id) |
| Salesforce | [Salesforce](../operations/workloads/index.md#salesforce) |

## Advanced Courses

| Course | Read |
|---|---|
| MediaAgent Advanced | [MediaAgents and deduplication](../architecture/design-standards/index.md#mediaagents-and-deduplication), [Procedures](../operations/procedures/index.md) |
| Working with Support | [Escalation](../troubleshooting/escalation/index.md), [Diagnostics](../troubleshooting/diagnostics/index.md) |

Source for all courses: [Course catalog for customers](https://community.commvault.com/readiverse-academy-60/readiverse-academy-customer-course-catalog-10789)

## Questions to Test Yourself

These are our own questions, not real exam questions.

??? question "A plan backs up SQL Server with an incremental schedule each hour. Are the logs safe?"
    No. For SQL Server, that schedule makes **differential** backups. The logs need a schedule of their own.

??? question "You blocked backups from 8 to 18. Log backups still run. Is it broken?"
    No. Backup windows don't apply to *Serverless log backups*.

??? question "You want 30, 90 and 365 days on a locked storage pool with deduplication. What do you do?"
    Make one storage pool and one copy for each time. Extended retention doesn't work there.

??? question "Threat Scan finds malware. What do you do before you restore?"
    Keep the old backups: **Disable data aging** for this resource. Then find the last clean one.

??? question "What comes first in a cleanroom: the web shop, or Active Directory?"
    Active Directory. Test that people can sign in. Then restore the rest.

??? question "What is the difference between a planned and an unplanned failover?"
    A planned one makes a last backup, and copies it. With an unplanned one, the changes since the last copy are lost.

## What This Map Doesn't Cover

- **Clumio, Storage Accelerator, Arlie and Indexing Advanced:** there is no page about them yet
- **Commvault as a service (SaaS):** our pages describe the software that you run yourself. Menus can be different
- **Google Workspace, SAP HANA, Nutanix, and machines in AWS and Azure:** no pages yet

## See also

- [Learning Path](index.md)
- [Plans](../operations/plans/index.md)
