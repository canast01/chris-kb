---
tags:
  - learning-path
  - powershell
description: "Learn PowerShell step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# PowerShell — Learning Path

<div class="kb-summary">
Learn PowerShell step by step: what to read, what to try, and how to check that you understand it.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Get: read\nsomething"
b: "Where: keep only\nwhat you need"
c: "Select: choose\nthe columns"
d: "Export or change"
a -> b -> c -> d
```

You need a Windows computer or a test server, with PowerShell 7.6 or newer. `Get-` commands only read, so they are safe to try.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works/index.md), [Design Standards](../architecture/design-standards/index.md), [Integrations](../architecture/integrations/index.md) and [Ports](../architecture/ports.md)

**Try:** `Get-Command`, `Get-Help Get-Service -Examples` and `Get-Service | Get-Member`

**You're ready when** you can find a command you've never used, without the internet.

## Step 2: build it

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade/index.md)

**Try:** install version 7 next to 5.1, and look at `$PSVersionTable` in both

**You're ready when** you know which of the two runs your script.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks/index.md), [Procedures](../operations/procedures/index.md), [Backup & Restore](../operations/backup-restore/index.md), [CLI Reference](../operations/cli-reference/index.md) and [Scripts](../operations/scripts/index.md)

**Try:** write a script with `-WhatIf`, and run it as a scheduled task

**You're ready when** a failed script gives an exit code, and somebody notices it.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control/index.md), [Authentication](../security/authentication/index.md), [Encryption](../security/encryption/index.md) and [Hardening](../security/hardening/index.md)

**Try:** store a password for a script without writing it down in the script

**You're ready when** you can explain why the execution policy isn't a security border.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues/index.md), [Diagnostics](../troubleshooting/diagnostics/index.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation/index.md)

**Try:** connect to a server with a wrong name, a wrong password and a closed port, and compare the errors

**You're ready when** you can tell the three apart by the message.

## What next

[Learn PowerShell](https://learn.microsoft.com/en-us/training/browse/?terms=powershell), free from Microsoft. For VMware, see [PowerCLI](../../../virtualization/vmware/products/powercli/index.md).
