---
tags:
  - esxi
  - learning-path
  - vmware
  - vsphere-8
description: "Learn ESXi step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# ESXi — Learning Path

<div class="kb-summary">
Learn ESXi step by step: what to read, what to try, and how to check that you understand it.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
m: "Virtual machines"
e: "ESXi shares out:"
c: "Processor,\nmemory"
n: "Network"
s: "Storage"
m -> e
e -> c
e -> n
e -> s
```

You need a **test system**. A small lab can run inside virtual machines. Never practice on real systems.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md), [Integrations](../architecture/integrations.md) and [Ports](../architecture/ports.md)

**Try:** open `esxtop` on a test host, and press `c`, `m`, `n` and `d`

**You're ready when** you can explain why a machine can wait for the processor although the host looks half empty.

## Step 2: build it

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade.md)

**Try:** install a host, set its address, time and name, and add it to vCenter

**You're ready when** you could build the second host in exactly the same way.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md), [Backup & Restore](../operations/backup-restore.md), [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md)

**Try:** put a host into maintenance mode, update it, and bring it back

**You're ready when** you know what to check **before** the restart: vSAN, HA, and where the machines go.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control.md), [Authentication](../security/authentication.md), [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**Try:** turn on lockdown mode, and get in with an exception user

**You're ready when** you can still reach a host when vCenter is down.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation.md)

**Try:** unplug a network cable in the lab, and find it in the logs

**You're ready when** you can tell apart: host down, management network down, storage gone.

## What next

[vSAN](../../vsan/learning-path/index.md) and [NSX](../../nsx/learning-path/index.md) both run inside ESXi.
