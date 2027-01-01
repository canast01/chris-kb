---
tags:
  - learning-path
  - vcenter
  - vmware
  - vsphere-8
description: "Learn vCenter Server step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# vCenter Server — Learning Path

<div class="kb-summary">
Learn vCenter Server step by step: what to read, what to try, and how to check that you understand it.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
u: "You"
v: "vCenter"
h: "ESXi hosts"
m: "Virtual machines"
u -> v -> h -> m
```

You need a **test system**. A small lab can run inside virtual machines. Never practice on real systems.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md), [Integrations](../architecture/integrations.md) and [Ports](../architecture/ports.md)

**Try:** find a machine, its host, its cluster and its datastore in the vSphere Client

**You're ready when** you can say what still works when vCenter is down.

## Step 2: build it

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade.md)

**Try:** install a test vCenter, and check its name in DNS **before** you start

**You're ready when** you know why the name of vCenter must be right from the first day.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md), [Backup & Restore](../operations/backup-restore.md), [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md)

**Try:** set up the daily backup, and restore it to a second appliance in the lab

**You're ready when** you have seen a restore work with your own eyes.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control.md), [Authentication](../security/authentication.md), [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**Try:** make a role that can only switch machines on and off

**You're ready when** you know who can delete a machine, and who can change rights.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation.md)

**Try:** look at all services with `service-control --status --all`, and find the log of one of them

**You're ready when** you check disk space, time, DNS and certificates before anything else.

## What next

[ESXi](../../esxi/learning-path/index.md), then [vSAN](../../vsan/learning-path/index.md) or [NSX](../../nsx/learning-path/index.md).
