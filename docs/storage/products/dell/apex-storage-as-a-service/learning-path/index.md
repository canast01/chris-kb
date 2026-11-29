---
tags:
  - dell
  - learning-path
description: "Recommended reading order for Dell APEX Storage as a Service. Follow these stages in order to build a complete mental model before working with it in..."
---
# Dell APEX Storage as a Service — Learning Path

<div class="kb-summary">
Recommended reading order for Dell APEX Storage as a Service. Follow these stages in order to build a complete mental model before working with it in production.

*Applies to: APEX Storage-as-a-Service*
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
**Goal:** Learn how the parts connect, and who does each task.

- [How It Works](../architecture/how-it-works/): deployment types and health data
- [Design Standards](../architecture/design-standards/): planning checklist
- [Integrations](../architecture/integrations/): how the systems connect
- [Network Requirements](../architecture/ports/): support gateway ports and servers

---

## Stage 2 — Deployment
**Goal:** Know what to agree on before an installation or upgrade.

- [Install & Upgrade](../operations/install-upgrade/): confirm tasks and timing with Dell

---

## Stage 3 — Operations
**Goal:** Check health without treating missing data as healthy.

- [Health Checks](../operations/health-checks/): daily checks and exit codes
- [API Reference](../operations/cli-reference/): what the Dell AIOps API can and can't do
- [Procedures](../operations/procedures/): incidents, maintenance, capacity and migrations
- [Backup & Restore](../operations/backup-restore/): separate copies and restore tests
- [Scripts](../operations/scripts/): the read-only health check

---

## Stage 4 — Security
**Goal:** Protect accounts, keys, data and support connections.

- [Access Control](../security/access-control/): who has access, and why
- [Authentication](../security/authentication/): sign-in and API keys
- [Encryption](../security/encryption/): keys and recovery
- [Hardening](../security/hardening/): security checklist

---

## Stage 5 — Troubleshooting
**Goal:** Collect evidence and get help without making things worse.

- [Common Issues](../troubleshooting/common-issues/): safe first checks
- [Diagnostics](../troubleshooting/diagnostics/): check each part
- [Escalation](../troubleshooting/escalation/): collect details and contact Dell

---

## See also

- [Apex Storage As A Service — Procedures](../operations/procedures/)
- [Apex Storage As A Service — Common Issues](../troubleshooting/common-issues/)
