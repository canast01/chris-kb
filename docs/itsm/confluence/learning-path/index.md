---
tags:
  - confluence
  - learning-path
description: "Learn to run Confluence in six steps, from spaces and permissions to upgrades and repairs, with a small exercise for each step."
---
# Confluence — Learning Path

<div class="kb-summary">
Learn to run Confluence in six steps. Each step has one exercise.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
a: "1. Use it"
b: "2. Parts"
c: "3. Install"
d: "4. Run it"
e: "5. Protect it"
f: "6. Repair it"
a -> b
b -> c
c -> d
d -> e
e -> f
```

Use a **test system** for all exercises. Never practise on the real one.

## 1. Use It

Learn spaces, pages, versions, labels and search. Read [Procedures](../operations/procedures/index.md).

**Exercise:** create a space with three pages. Restrict one page, and sign in as another person. What can you see?

## 2. Know the Parts

Read [How It Works](../architecture/how-it-works/index.md) and [Ports](../architecture/ports.md).

**Exercise:** on paper, draw a cluster with two nodes. For each part, write what stops if it fails.

## 3. Install

Read [Initial Deployment](../deploy/index.md).

**Exercise:** install Confluence with PostgreSQL. Show that the database uses UTF-8.

## 4. Run It

Read [Health Checks](../operations/health-checks/index.md), [Backup and Restore](../operations/backup-restore/index.md) and [Install and Upgrade](../operations/install-upgrade/index.md).

**Exercise:** make a backup, delete a page for good, and get it back in a second test system. **This is the most important exercise.**

## 5. Protect It

Read [Access Control](../security/access-control/index.md), [Authentication](../security/authentication/index.md) and [Hardening](../security/hardening/index.md).

**Exercise:** find every space that people can read without signing in. Use [open-spaces.sh](../operations/scripts/index.md#open-spaces).

## 6. Repair It

Read [Common Issues](../troubleshooting/common-issues/index.md) and [Diagnostics](../troubleshooting/diagnostics/index.md).

**Exercise:** stop the database, and look at the log. Which lines tell you what happened?

## You're Ready When You Can Answer These

- Where is the search index, and why isn't it in the backup?
- A page has no restriction, but a person still can't open it. Why?
- Who can read a restricted page anyway?
- Which files must be in place **before** a restored Confluence starts for the first time?
- Why can't you go from 11.0 to 11.1 without stopping?

## See also

- [FAQ](../operations/faq.md)
- [Release Notes](../release-notes.md)
