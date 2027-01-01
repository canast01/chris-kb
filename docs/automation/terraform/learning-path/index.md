---
tags:
  - learning-path
  - terraform
description: "Learn Terraform step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# Terraform — Learning Path

<div class="kb-summary">
Learn Terraform step by step: what to read, what to try, and how to check that you understand it.

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "Code:\nwhat you want"
p: "plan:\nshows the changes"
a: "apply:\nmakes them"
s: "State:\nwhat Terraform manages"
c -> p -> a -> s
s -> p: "compares"
```

You can start without a cloud account: the provider `local` only makes files on your computer. Never practice on real servers.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works/index.md), [Design Standards](../architecture/design-standards/index.md), [Integrations](../architecture/integrations/index.md) and [Ports](../architecture/ports.md)

**Try:** install Terraform, make a file with `local_file`, change its text, and read the plan each time

**You're ready when** you can say what happens if someone deletes the real object, and what happens if you lose the state.

## Step 2: build it

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade/index.md)

**Try:** store the state in a shared place with locking, and turn on versions there

**You're ready when** two people can work on the same project, and the second one is told to wait.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks/index.md), [Procedures](../operations/procedures/index.md), [Backup & Restore](../operations/backup-restore/index.md), [CLI Reference](../operations/cli-reference/index.md) and [Scripts](../operations/scripts/index.md)

**Try:** rename an object with a `moved` block, and check that the plan deletes nothing

**You're ready when** you read each plan to the end, and you know what `must be replaced` means.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control/index.md), [Authentication](../security/authentication/index.md), [Encryption](../security/encryption/index.md) and [Hardening](../security/hardening/index.md)

**Try:** find all people who can read your state

**You're ready when** no password is in your code, and you know which ones are in the state.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues/index.md), [Diagnostics](../troubleshooting/diagnostics/index.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation/index.md)

**Try:** change an object by hand, and find the difference with `terraform plan`

**You're ready when** you know when `force-unlock` is safe: only if nobody else is working.

## What next

[Terraform labs](https://developer.hashicorp.com/terraform/tutorials), free from HashiCorp.
