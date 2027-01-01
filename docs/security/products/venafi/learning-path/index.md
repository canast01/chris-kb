---
tags:
  - learning-path
  - security
description: "Learn Venafi step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# Venafi — Learning Path

<div class="kb-summary">
Learn Venafi step by step: what to read, what to try, and how to check that you understand it.

*Applies to: Venafi Trust Protection Foundation 24.1 to 26.2, self-hosted*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "CA"
v: "Venafi"
s: "Servers"
p: "People and\nprograms"
p -> v: "ask"
c -> v: "gives\ncertificates"
v -> s: "installs\nthem"
```

## Before you begin

First learn what a [certificate](../../../../networking/protocols/tls/index.md) is. Then use a test server with a test CA.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works/index.md), [Design Standards](../architecture/design-standards/index.md), [Integrations](../architecture/integrations/index.md) and [Ports](../architecture/ports.md)

**Try:** follow one certificate from the request to the server

**You're ready when** you can say what happens to your websites if Venafi is down for a day. (Nothing, unless a certificate ends.)

## Step 2: build it

**Read:**  and [Install & Upgrade](../operations/install-upgrade/index.md)

**Try:** read the list of supported versions, and find yours

**You're ready when** you know which upgrades you can do directly.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks/index.md), [Procedures](../operations/procedures/index.md), [Backup & Restore](../operations/backup-restore/index.md), [CLI Reference](../operations/cli-reference/index.md) and [Scripts](../operations/scripts/index.md)

**Try:** request, renew and revoke a certificate on a test server

**You're ready when** you check the **real server** after a renewal, not only Venafi.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control/index.md), [Authentication](../security/authentication/index.md), [Encryption](../security/encryption/index.md) and [Hardening](../security/hardening/index.md)

**Try:** make a token that can only read

**You're ready when** you know where the encryption key of the database is, and that a backup without it is useless.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues/index.md), [Diagnostics](../troubleshooting/diagnostics/index.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation/index.md)

**Try:** find the stage at which a failed certificate stopped

**You're ready when** you can say if the fault is at the CA, in Venafi, or on the server.
