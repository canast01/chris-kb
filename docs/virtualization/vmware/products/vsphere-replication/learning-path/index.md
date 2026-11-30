---
tags:
  - learning-path
  - vmware
  - vsphere-replication
description: "A suggested order for learning vSphere Replication, from how data moves to safe recovery."
---
# vSphere Replication — Learning Path

<div class="kb-summary">
A suggested order for learning vSphere Replication, from how data moves to safe recovery.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: right

S1: "Architecture" {shape: rectangle}
S2: "Deploy" {shape: rectangle}
S3: "Operations" {shape: rectangle}
S4: "Security" {shape: rectangle}
S5: "Troubleshoot" {shape: rectangle}

S1 -> S2
S2 -> S3
S3 -> S4
S4 -> S5
```

## Stage 1 — Architecture
**Goal**: Understand how changes reach the target, and what that means for recovery.
**Read in this order**:
- [How It Works](../architecture/how-it-works/) — legacy and Enhanced data paths, RPOs and recovery points
- [Design Standards](../architecture/design-standards/) — limits, bandwidth, storage and recovery planning
- [Integrations](../architecture/integrations/) — vCenter, Site Recovery, storage and encryption

**Why first**: the data path, bandwidth and RPO decide what you can recover.

---

## Stage 2 — Deployment
**Goal**: Set up both sites safely, then protect one test VM.
**Read**:
- [Deploy](../deploy/) — planning, setting up both sites and testing safely
- [Install & Upgrade](../operations/install-upgrade/) — supported upgrades and the move to the 9.1 appliance

**Why second**: check both sites before you protect real VMs.

---

## Stage 3 — Operations
**Goal**: Check replication and test recovery **without starting a real one**.
**Read in this order**:
- [Health Checks](../operations/health-checks/) — checking every expected VM, RPO, replica and alert
- [CLI Reference](../operations/cli-reference/) — finding supported tools, and removing unsafe commands
- [Procedures](../operations/procedures/) — replication, **safe recovery tests**, real recovery and failback
- [Backup & Restore](../operations/backup-restore/) — why replication isn't a backup, and how to plan recovery
- [Scripts](../operations/scripts/) — why the old scripts were removed, and how to check every VM

**Why third**: test recovery plans regularly, but **never use Recover as the test**.

---

## Stage 4 — Security
**Goal**: Protect replication and limit who can recover VMs.
**Read**:
- [Access Control](../security/access-control/) — separate replication, testing and recovery roles
- [Authentication](../security/authentication/) — protecting accounts, site pairs, certificates and API access
- [Encryption](../security/encryption/) — replication encryption, keys, certificates and target storage
- [Hardening](../security/hardening/) — limiting access without blocking replication

**Why fourth**: replication needs the right access, certificates and keys at both sites.

---

## Stage 5 — Troubleshooting
**Goal**: Find the cause of replication problems without risking either copy.
**Read**:
- [Common Issues](../troubleshooting/common-issues/) — network, RPO, storage, replication and recovery problems
- [Diagnostics](../troubleshooting/diagnostics/) — checking both sites and collecting support bundles safely
- [Escalation](../troubleshooting/escalation/) — protecting both copies before you contact Broadcom

**Why last**: Troubleshooting makes most sense once you know the normal operating state.

---

## See also

- [vSphere Replication — Deploy](../deploy/)
- [vSphere Replication — Procedures](../operations/procedures/)
- [vSphere Replication — Common Issues](../troubleshooting/common-issues/)
