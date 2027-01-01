---
tags:
  - learning-path
  - nsx
  - nsx-4
  - vmware
description: "Learn NSX step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# NSX — Learning Path

<div class="kb-summary">
Learn NSX step by step: what to read, what to try, and how to check that you understand it.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
v: "Virtual machine"
f: "Firewall at its\nnetwork card"
1: "Tier-1 gateway"
0: "Tier-0 gateway\non Edge nodes"
p: "Physical network"
v -> f -> 1 -> 0 -> p
```

You need a **test system**. A small lab can run inside virtual machines. Never practice on real systems. Learn [ESXi](../../esxi/learning-path/index.md) and the basics of routing first.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md), [Integrations](../architecture/integrations.md) and [Ports](../architecture/ports.md)

**Try:** draw the way of a packet between two machines on different hosts

**You're ready when** you can explain why traffic keeps flowing when all managers are down.

## Step 2: build it

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade.md)

**Try:** test the packet size between two hosts before you build a network on top

**You're ready when** you know why the physical switches need an MTU of at least 1600, better 9000.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md), [Backup & Restore](../operations/backup-restore.md), [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md)

**Try:** make a network, connect two machines, and follow a packet with *Traceflow*

**You're ready when** you can see in one minute if a firewall rule drops something.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control.md), [Authentication](../security/authentication.md), [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**Try:** put vCenter and the **first** NSX Manager on the exclusion list

**You're ready when** you can write a last rule that says "drop", and still get in.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation.md)

**Try:** stop one Edge node in the lab, and watch the other take over

**You're ready when** you can tell apart: tunnel down, routing down, firewall rule.

## What next

[VCF Operations for networks](../../aria-operations-for-networks/index.md) shows all connections, which helps before you write firewall rules.
