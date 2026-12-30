---
tags:
  - jira
  - learning-path
description: "Learn to run Jira in six steps, from the main ideas to upgrades and repairs, with a small exercise for each step."
---
# Jira — Learning Path

<div class="kb-summary">
Learn to run Jira in six steps, with an exercise for each.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
a: "1 Ideas"
b: "2 Install"
c: "3 Daily work"
d: "4 Access"
e: "5 Care"
f: "6 Problems"
a -> b
b -> c
c -> d
d -> e
e -> f
```

Use a **test system** for the exercises. A free evaluation license is enough, if Atlassian still offers one to you. Otherwise use a free Jira Cloud site for steps 1, 3 and 4.

## 1. The Main Ideas

**Read:** [How It Works](../architecture/how-it-works/index.md), [Architecture Standards](../architecture/design-standards/index.md)

**Remember:** many projects can share one workflow or permission scheme. A change hits all of them.

**Exercise:** open a project, and find out which other projects use its permission scheme.

## 2. Install

**Read:** [Initial Deployment](../deploy/index.md), [Ports](../architecture/ports.md)

**Exercise:** install Jira with PostgreSQL. Find the local home, the database settings and the log.

## 3. Daily Work

**Read:** [Procedures](../operations/procedures/index.md), [CLI Reference](../operations/cli-reference/index.md)

**Exercise:** write a JQL search for open tickets that nobody changed for 30 days. Then get the same list with the REST API.

## 4. Access

**Read:** [Access Control](../security/access-control/index.md), [Authentication](../security/authentication/index.md), [Hardening](../security/hardening/index.md)

**Exercise:** hide one project from everyone outside one group. Check it with a second account.

## 5. Care

**Read:** [Health Checks](../operations/health-checks/index.md), [Backup and Restore](../operations/backup-restore/index.md), [Install and Upgrade](../operations/install-upgrade/index.md)

**Exercise:** make a backup, and restore it on a second server. Turn off mail there first. Write down how long it takes.

## 6. Problems

**Read:** [Common Issues](../troubleshooting/common-issues/index.md), [Diagnostics](../troubleshooting/diagnostics/index.md), [Escalation](../troubleshooting/escalation/index.md)

**Exercise:** stop the database of your test system. See what Jira shows, and find the first error in the log.

## See also

- [FAQ](../operations/faq.md)
- [Release Notes](../release-notes.md)
