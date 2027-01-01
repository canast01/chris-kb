---
tags:
  - learning-path
  - srm
  - vmware
description: "Learn Site Recovery Manager step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# Site Recovery Manager — Learning Path

<div class="kb-summary">
Learn Site Recovery Manager step by step: what to read, what to try, and how to check that you understand it.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Protected site:\nmachines run here"
c: "Copies of the data"
b: "Recovery site"
p: "Recovery plan:\nwhat starts when"
a -> c: "replication"
c -> b
p -> b
```

You need a **test system**. A small lab can run inside virtual machines. Never practice on real systems. Without two sites, read the pages and watch a real test.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md), [Integrations](../architecture/integrations.md) and [Ports](../architecture/ports.md)

**Try:** name the four actions: test, planned migration, disaster recovery and reprotect

**You're ready when** you know which of them stops the machines at the first site.

## Step 2: build it

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade.md)

**Try:** pair two sites, and look closely at the certificate before you accept it

**You're ready when** you can say what your plan needs that SRM does **not** copy: DNS, sign-in, backup.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md), [Backup & Restore](../operations/backup-restore.md), [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md)

**Try:** run a test with a network that reaches nothing else, and clean up afterwards

**You're ready when** the last test is less than 6 months old, and the people who own the applications checked it.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control.md), [Authentication](../security/authentication.md), [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**Try:** list everybody who can start a recovery

**You're ready when** a test and a real recovery need different rights.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation.md)

**Try:** read an old recovery report, and find the slowest step

**You're ready when** you know what **not** to retry before you have saved the logs of both sites.

## What next

[SRDF/S](../../../../../storage/products/dell/srdf-s/learning-path/index.md), if your storage does the copying.
