---
tags:
  - dell
  - learning-path
description: "Learn Dell APEX Storage as a Service step by step: who does what, what to read, and how to check health."
---
# Dell APEX Storage as a Service — Learning Path

<div class="kb-summary">
Learn APEX Storage as a Service step by step, and find out who does what.

*Applies to: APEX Storage-as-a-Service*
</div>

```d2
direction: right
y: "You: users, data, backups"
s: "Storage system at your site"
g: "Support gateway"
d: "Dell: health data and support"
y -> s: "use"
s -> g: "health data"
g -> d
d -> s: "agreed tasks"
```

## Stage 1 — Architecture
**Goal:** Learn how the parts connect, and who does each task.

- [How It Works](../architecture/how-it-works.md): deployment types and health data
- [Design Standards](../architecture/design-standards.md): planning checklist
- [Integrations](../architecture/integrations.md): how the systems connect
- [Network Requirements](../architecture/ports.md): support gateway ports and servers

---

## Stage 2 — Deployment
**Goal:** Know what to agree on before an installation or upgrade.

- [Install & Upgrade](../operations/install-upgrade.md): confirm tasks and timing with Dell

---

## Stage 3 — Operations
**Goal:** Check health without treating missing data as healthy.

- [Health Checks](../operations/health-checks.md): daily checks and exit codes
- [API Reference](../operations/cli-reference.md): what the Dell AIOps API can and can't do
- [Procedures](../operations/procedures.md): incidents, maintenance, capacity and migrations
- [Backup & Restore](../operations/backup-restore.md): separate copies and restore tests
- [Scripts](../operations/scripts.md): the read-only health check

---

## Stage 4 — Security
**Goal:** Protect accounts, keys, data and support connections.

- [Access Control](../security/access-control.md): who has access, and why
- [Authentication](../security/authentication.md): sign-in and API keys
- [Encryption](../security/encryption.md): keys and recovery
- [Hardening](../security/hardening.md): security checklist

---

## Stage 5 — Troubleshooting
**Goal:** Collect evidence and get help without making things worse.

- [Common Issues](../troubleshooting/common-issues.md): safe first checks
- [Diagnostics](../troubleshooting/diagnostics.md): check each part
- [Escalation](../troubleshooting/escalation.md): collect details and contact Dell

---

## See also

- [Apex Storage As A Service — Procedures](../operations/procedures.md)
- [Apex Storage As A Service — Common Issues](../troubleshooting/common-issues.md)
