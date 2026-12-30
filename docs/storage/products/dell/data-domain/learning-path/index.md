---
tags:
  - dell
  - learning-path
description: "A reading order for learning Dell PowerProtect Data Domain."
---
# Dell Data Domain (PowerProtect DD) — Learning Path

<div class="kb-summary">
What to read first, and what to read next.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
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

## 1. Architecture

- [How It Works](../architecture/how-it-works/): how duplicate data is removed and where backups are stored
- [Integrations](../architecture/integrations/): how backup software connects
- [Ports](../architecture/ports/): what to open on the firewall
- [Design Standards](../architecture/design-standards/): names, space limits and retention lock

## 2. Deploy

- [Release Notes](../release-notes/): which version to run
- [Install & Upgrade](../operations/install-upgrade/): what to check before an upgrade

## 3. Operations

- [Health Checks](../operations/health-checks/): what to check every day
- [Procedures](../operations/procedures/): adding storage, and when cleaning is safe
- [Backup & Restore](../operations/backup-restore/): restores, failover and failback

## 4. Security

- [Access Control](../security/access-control/) and [Authentication](../security/authentication/): who can sign in, and how
- [Encryption](../security/encryption/): what to decide first, and how to protect the keys
- [Hardening](../security/hardening/): a security checklist

## 5. Troubleshoot

- [Common Issues](../troubleshooting/common-issues/): find your problem
- [Diagnostics](../troubleshooting/diagnostics/): collect the facts
- [Escalation](../troubleshooting/escalation/): when to contact Dell, and what not to do

Dell's own training covers more than these pages do.

---

## See also

- [Data Domain — Procedures](../operations/procedures/)
- [Data Domain — Common Issues](../troubleshooting/common-issues/)
