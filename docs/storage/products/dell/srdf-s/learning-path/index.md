---
tags:
  - dell
  - learning-path
description: "Learn SRDF/S step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# SRDF/S — Learning Path

<div class="kb-summary">
Learn SRDF/S step by step: what to read, what to try, and how to check that you understand it.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
h: "The server writes"
1: "Storage A (R1)"
2: "Storage B (R2)"
o: "The server gets\nits OK"
h -> 1 -> 2
2 -> o: "only now"
```

**Never practice on real pairs.** One command in the wrong direction overwrites the good copy. Queries are safe.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md), [Integrations](../architecture/integrations.md) and [Ports](../architecture/ports.md)

**Try:** explain why distance makes every write slower

**You're ready when** you can explain why a mistake, such as a deleted table, is on both sides at once.

## Step 2: build it

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade.md)

**Try:** write down the direction of the first copy, and let a second person check it

**You're ready when** you know which side gets overwritten.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md), [Backup & Restore](../operations/backup-restore.md), [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md)

**Try:** run the read-only queries, and save the output on a good day

**You're ready when** you notice if a pair is **missing** from the list, not only if one is broken.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control.md), [Authentication](../security/authentication.md), [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**Try:** list everybody who can change the pairs

**You're ready when** there are few of them, and one can always be reached.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation.md)

**Try:** take an old state from both sites, and say what you'd do first

**You're ready when** your first answer is "find out which copy is right", not "resume".

## What next

[SRDF/A](../../srdf-a/index.md) for long distances.
