---
tags:
  - dell
  - learning-path
description: "Learn Dell CloudIQ (now Dell AIOps) step by step: what to read, and a question to check each step."
---
# Dell CloudIQ — Learning Path

<div class="kb-summary">
Learn CloudIQ step by step: what to read, and a question to check that you understand each step.

*Applies to: CloudIQ, now called Dell AIOps*
</div>

**CloudIQ is now called Dell AIOps.** The newest pages are in the [Dell AIOps section](../../dell-aiops/index.md), so start there if you're new. Learn this picture first:

```d2
direction: right
s: "Your storage systems"
g: "Secure connect gateway"
c: "CloudIQ (Dell AIOps)" {shape: cloud}
u: "You: scores, issues, forecasts"
s -> g: "health data"
g -> c: "HTTPS"
c -> u
u -> s: "you fix it here"
```

## Step 1: How it works

**Goal:** explain how the data travels, and what CloudIQ can't do.

1. [How It Works](../architecture/how-it-works.md): the path of the data, and health scores
2. [Design Standards](../architecture/design-standards.md): names, sizes and a checklist
3. [Integrations](../architecture/integrations.md): mail, webhooks and the REST API
4. [Ports](../architecture/ports.md): what the firewall must allow

**Check yourself:** what does a **gray** health score mean?

## Step 2: Set it up

**Goal:** connect a system and see its data.

1. [Deploy](../deploy/index.md): connect systems through the gateway
2. [Install and Upgrade](../operations/install-upgrade.md): what Dell updates, and what you update

**Check yourself:** a new system shows no data. Which part do you check first?

## Step 3: Use it every day

**Goal:** find a problem before users do.

1. [Health Checks](../operations/health-checks.md): the daily routine
2. [Alerts](../operations/alerts.md): kinds of alerts, and who gets them
3. [Recommendations](../operations/recommendations.md): advice, and how to act on it
4. [Capacity](../operations/capacity.md): when will it be full?
5. [Reports](../operations/reports.md): what to send, and to whom
6. [Procedures](../operations/procedures.md): common tasks
7. [CLI Reference](../operations/cli-reference.md): the REST API
8. [Scripts](../operations/scripts.md): why the old scripts were removed

**Check yourself:** where do you clear an alert: in CloudIQ, or on the storage system?

## Step 4: Make it safe

**Goal:** limit who sees what, and protect the keys.

1. [Access Control](../security/access-control.md): roles
2. [Authentication](../security/authentication.md): sign-in and API keys
3. [Encryption](../security/encryption.md): data on its way to Dell
4. [Hardening](../security/hardening.md): a security checklist

**Check yourself:** your health data leaves your site. Who approved that?

## Step 5: Fix it

**Goal:** find out why data is missing or old.

1. [Common Issues](../troubleshooting/common-issues.md): first checks
2. [Known Issues](../troubleshooting/known-issues.md): problems to look out for
3. [Diagnostics](../troubleshooting/diagnostics.md): test the gateway and the connection
4. [Escalation](../troubleshooting/escalation.md): what to send to Dell

**Check yourself:** does "no alerts" prove that everything is healthy?

## See also

- [CloudIQ — Procedures](../operations/procedures.md)
- [CloudIQ — Common Issues](../troubleshooting/common-issues.md)
- [Dell AIOps](../../dell-aiops/index.md)
