---
tags:
  - learning-path
  - windows
description: "Learn Active Directory step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# Active Directory — Learning Path

<div class="kb-summary">
Learn Active Directory step by step: what to read, what to try, and how to check that you understand it.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
u: "Computer or person"
n: "DNS: where is a\ndomain controller?"
1: "Domain\ncontroller 1"
2: "Domain\ncontroller 2"
u -> n
n -> 1
1 <-> 2: "copy each\nother"
```

You need two virtual machines with Windows Server. Microsoft gives out [test versions](https://www.microsoft.com/en-us/evalcenter/) for 180 days. Never practice on a real domain.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md), [Integrations](../architecture/integrations.md) and [Ports](../architecture/ports.md)

**Try:** find the five FSMO roles with `netdom query fsmo`

**You're ready when** you can say what stops working if DNS is wrong. (Nearly everything.)

## Step 2: build it

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade.md)

**Try:** build a domain with two controllers, and check that each has a copy

**You're ready when** you know why one domain controller is never enough.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md), [Backup & Restore](../operations/backup-restore.md), [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md)

**Try:** delete a user, and bring them back from the Recycle Bin

**You're ready when** you know why you must not go back to an old snapshot of a domain controller without care.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control.md), [Authentication](../security/authentication.md), [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**Try:** give the help desk the right to reset passwords, and nothing else

**You're ready when** domain administrators sign in only to domain controllers.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation.md)

**Try:** lock an account, and find the computer that did it

**You're ready when** you check DNS, time and replication before anything else.
