---
tags:
  - dell
  - learning-path
description: "Learn Dell AIOps (formerly CloudIQ) step by step: what to read, and a question to check each step."
---
# Dell AIOps — Learning Path

<div class="kb-summary">
Learn Dell AIOps step by step: what to read, and a question to check that you understand each step.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

Learn this picture first:

```d2
direction: down
s: "Your storage systems"
g: "Secure connect gateway"
c: "Dell AIOps" {shape: cloud}
u: "You: scores, issues, forecasts"
s -> g: "health data"
g -> c: "HTTPS"
c -> u
u -> s: "you fix it here"
```

## Step 1: How it works

**Goal:** explain how the data travels, and what Dell AIOps can't do.

1. [How It Works](../architecture/how-it-works.md): the path of the data, health scores, and how long data is kept
2. [Ports](../architecture/ports.md): what the firewall must allow
3. [Integration](../architecture/integrations.md): emails, webhooks and the REST API

**Check yourself:** what does a **gray** health score mean?

## Step 2: Set it up

**Goal:** connect a system and see its data.

1. [Deploy](../deploy/index.md): the gateway, and how each system connects
2. [Standards](../architecture/design-standards.md): names, tags and who gets which alert
3. [Lifecycle](../lifecycle/index.md): what Dell updates, and what you update

**Check yourself:** a new system shows no data. Which part do you check first?

## Step 3: Use it every day

**Goal:** find a problem before users do.

1. [Health Checks](../operations/health-checks.md): the daily routine
2. [Alerts](../alerts/index.md): kinds of alerts, and who gets them
3. [Insights](../insights/index.md): performance, and when storage will be full
4. [Recommendations](../recommendations/index.md): advice, and the feature that can make changes
5. [Procedures](../operations/procedures.md): common tasks
6. [Reporting](../reporting/index.md): what to send, and to whom
7. [CLI Reference](../cli-reference/index.md) and [Scripts](../scripts/index.md): the REST API, and safe checks

**Check yourself:** where do you clear an alert: in Dell AIOps, or on the storage system?

## Step 4: Make it safe

**Goal:** limit who sees what, and protect the keys.

1. [Security](../security/index.md): roles, sign-in, API keys, encryption and the Collector

**Check yourself:** your health data leaves your site. Who approved that?

## Step 5: Fix it

**Goal:** find out why data is missing or old.

1. [Troubleshooting](../troubleshooting/index.md): first checks
2. [Known Issues](../troubleshooting/known-issues.md): things that look like a bug, but usually aren't
3. [Diagnostics](../troubleshooting/diagnostics.md): test the gateway and the connection
4. [Vendor Support](../vendor-support/index.md): what to send to Dell

**Check yourself:** does "no alerts" prove that everything is healthy?

## See also

- [Dell AIOps — Overview](../index.md)
- [Secure Connect Gateway](../../secure-connect-gateway/index.md)
