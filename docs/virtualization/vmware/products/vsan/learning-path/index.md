---
tags:
  - learning-path
  - vmware
  - vsan
  - vsphere-8
description: "Learn vSAN step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# vSAN — Learning Path

<div class="kb-summary">
Learn vSAN step by step: what to read, what to try, and how to check that you understand it.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "Policy: how many\nfailures to survive"
o: "The disk of\na machine"
1: "Copy on host 1"
2: "Copy on host 2"
w: "Vote on host 3"
p -> o
o -> 1
o -> 2
o -> w
```

This is a mirror, the simplest policy. The third host has no data. Its vote decides who is right if the other two lose contact.

You need a **test system**. A small lab can run inside virtual machines. Never practice on real systems. Learn [ESXi](../../esxi/learning-path/index.md) first.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md), [Integrations](../architecture/integrations.md), [Ports](../architecture/ports.md), [Component States](../architecture/component-states.md) and [Resync](../architecture/resync-mechanics.md)

**Try:** look at a machine under *Monitor → vSAN → Virtual Objects*, and find the hosts with its copies

**You're ready when** you can say what happens if one host fails, and what happens if a second one follows.

## Step 2: build it

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade.md)

**Try:** build a cluster with 3 hosts, and run all health checks

**You're ready when** you know why 4 hosts are better than 3.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md), [Backup & Restore](../operations/backup-restore.md), [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md)

**Try:** put a host into maintenance mode with *Ensure accessibility*, and watch *Resyncing Objects* afterwards

**You're ready when** you never restart a second host while vSAN is still copying.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control.md), [Authentication](../security/authentication.md), [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**Try:** list everybody who can change a storage policy

**You're ready when** you know why your encryption keys must not be on the vSAN they protect.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation.md)

**Try:** pull a disk in the lab, and follow the repair

**You're ready when** you can tell apart `absent` and `degraded`, and know what vSAN does in each case.

## What next

[NSX](../../nsx/learning-path/index.md)
