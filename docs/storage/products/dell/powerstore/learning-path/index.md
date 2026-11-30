---
tags:
  - dell
  - learning-path
description: "Recommended reading order for Dell PowerStore. Follow these stages in order to build a complete mental model before working with it in production."
---
# Dell PowerStore — Learning Path

<div class="kb-summary">
Recommended reading order for Dell PowerStore. Follow these stages in order to build a complete mental model before working with it in production.

*Applies to: PowerStore T, Q and X models. Features depend on the model and version.*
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

**Goal:** explain how PowerStore works, and what can still cause data loss.

1. [How It Works](../architecture/how-it-works.md): nodes, appliances, copies and Metro
2. [Design Standards](../architecture/design-standards.md): models, failures and growth
3. [Integrations](../architecture/integrations.md): safe access for other tools
4. [Ports](../architecture/ports.md): safe firewall changes

**Check yourself:** what could still cause data loss when you use Metro?

---

## Stage 2: Deploy and Upgrade

**Goal:** set up PowerStore without overwriting data, and choose a supported upgrade.

1. [Deploy](../deploy/index.md): plan, set up and check the array
2. [Install and Upgrade](../operations/install-upgrade.md): paths for each model

**Check yourself:** why can't PowerStore X follow the T model upgrade path?

---

## Stage 3: Operations

**Goal:** check, change and recover storage safely.

1. [Health Checks](../operations/health-checks.md): find failed and missing checks
2. [CLI Reference](../operations/cli-reference.md): command format and array safety
3. [Procedures](../operations/procedures.md): storage, replication and recovery
4. [Backup and Restore](../operations/backup-restore.md): separate backups and the Recycle Bin
5. [Scripts](../operations/scripts.md): how to avoid false passes

**Check yourself:** what happens to a volume's snapshots when you delete the volume?

---

## Stage 4: Security

**Goal:** protect access and keys without locking people out.

1. [Access Control](../security/access-control.md): roles, hosts and second approvals
2. [Authentication](../security/authentication.md): sign-in and emergency access
3. [Encryption](../security/encryption.md): keys, certificates and erasing
4. [Hardening](../security/hardening.md): networks, updates and logs

**Check yourself:** what must you download after every key rotation, and why?

---

## Stage 5: Troubleshoot

**Goal:** respond to a problem without making it worse.

1. [Common Issues](../troubleshooting/common-issues.md): first checks
2. [Known Issues](../troubleshooting/known-issues.md): fixed and open issues in 4.3.1.3
3. [Diagnostics](../troubleshooting/diagnostics.md): read-only evidence
4. [Escalation](../troubleshooting/escalation.md): how to get help

**Check yourself:** what must you block before you promote a Metro site?

This path builds working knowledge. **It doesn't cover every exam topic.** Use Dell's
official exam guide and hands-on practice too.

---

## See also

- [Powerstore — Deploy](../deploy/)
- [Powerstore — Procedures](../operations/procedures/)
- [Powerstore — Common Issues](../troubleshooting/common-issues/)
