---
tags:
  - learning-path
  - python
description: "Learn Python step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# Python — Learning Path

<div class="kb-summary">
Learn Python step by step: what to read, what to try, and how to check that you understand it.

*Applies to: Python 3.11 to 3.15, checked on 2026-12-31*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
s: "Your script"
e: "Its own environment\nwith fixed versions"
p: "Secrets come\nfrom outside"
t: "Servers and\nweb services"
e -> s
p -> s
s -> t: "asks, changes"
```

You need Python 3.14 or 3.15 on your own computer. If you have never written code, do the [official tutorial](https://docs.python.org/3/tutorial/) up to chapter 5 first.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works/index.md), [Design Standards](../architecture/design-standards/index.md), [Integrations](../architecture/integrations/index.md) and [Ports](../architecture/ports.md)

**Try:** write a script that reads a list of names from a file, and prints them sorted

**You're ready when** you can say why each project gets its own environment.

## Step 2: build it

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade/index.md)

**Try:** make an environment, install `requests`, and get the same versions on a second computer

**You're ready when** you can delete the environment and build it again in a minute.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks/index.md), [Procedures](../operations/procedures/index.md), [Backup & Restore](../operations/backup-restore/index.md), [CLI Reference](../operations/cli-reference/index.md) and [Scripts](../operations/scripts/index.md)

**Try:** run a script on a schedule, with a log

**You're ready when** you notice the next morning if it did **not** run.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control/index.md), [Authentication](../security/authentication/index.md), [Encryption](../security/encryption/index.md) and [Hardening](../security/hardening/index.md)

**Try:** move a password out of a script, into a protected file or a vault

**You're ready when** none of your scripts holds a password, and none turns off certificate checks.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues/index.md), [Diagnostics](../troubleshooting/diagnostics/index.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation/index.md)

**Try:** break something on purpose, and read the error from the bottom up

**You're ready when** you find the line and the cause without help.
