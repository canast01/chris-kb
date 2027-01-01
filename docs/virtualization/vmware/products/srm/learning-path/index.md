---
tags:
  - learning-path
  - srm
  - vmware
description: "Recommended reading order for VMware Site Recovery Manager (SRM). Follow these stages in order to build a complete mental model before working with it in production."
---
# Site Recovery Manager — Learning Path

<div class="kb-summary">
Recommended reading order for VMware Site Recovery Manager (SRM). Follow these stages in order to build a complete mental model before working with it in production.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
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

## Stage 1: Architecture

**Goal:** explain what SRM does during a test, planned migration, disaster recovery and
reprotect.

1. [How It Works](../architecture/how-it-works.md): recovery types, placeholders and failback
2. [Design Standards](../architecture/design-standards.md): targets, replication and plans
3. [Integrations](../architecture/integrations.md): storage, networks, NSX and roles
4. [Ports](../architecture/ports.md): connections and safe firewall changes

**Check yourself:** why can a test change production, even when its VMs are isolated?

---

## Stage 2: Deploy

**Goal:** set up both sites in the right order.

1. [Deploy](../deploy/index.md): check versions, choose the right vCenter and pair the sites
2. [Install and Upgrade](../operations/install-upgrade.md): backups and upgrade order

**Check yourself:** which vCenter choice can't be changed later, and why doesn't a snapshot
replace a database backup?

---

## Stage 3: Operations

**Goal:** check, test and recover without putting production at risk.

1. [Health Checks](../operations/health-checks.md): find missing VMs and old replicas
2. [Procedures](../operations/procedures.md): safe tests, recovery, reprotect and failback
3. [Backup and Restore](../operations/backup-restore.md): database backups and exports
4. [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md):
   why these pages don't have commands or scripts that control a recovery

**Check yourself:** a plan says **Ready** after reprotect. What else must you check?

---

## Stage 4: Security

**Goal:** control who can start a recovery, and protect keys and credentials.

1. [Access Control](../security/access-control.md): roles and service accounts
2. [Authentication](../security/authentication.md): sign-in and stored credentials
3. [Encryption](../security/encryption.md): VM keys and certificates
4. [Hardening](../security/hardening.md): updates, protected files and logs

**Check yourself:** will your encrypted VMs start if the protected site is down? How do you
know?

---

## Stage 5: Troubleshoot

**Goal:** work safely when a recovery goes wrong.

1. [Common Issues](../troubleshooting/common-issues.md): what to check first
2. [Known Issues](../troubleshooting/known-issues.md): problems from Broadcom's 9.0 guide
3. [Diagnostics](../troubleshooting/diagnostics.md): logs from both sites
4. [Escalation](../troubleshooting/escalation.md): how to get help

**Check yourself:** a real recovery fails. What must you check **before** running it again?

This path builds working knowledge. **It doesn't replace the official exam guide or
hands-on practice.**

---

## See also

- [SRM — Deploy](../deploy/)
- [SRM — Procedures](../operations/procedures/)
- [SRM — Common Issues](../troubleshooting/common-issues/)
