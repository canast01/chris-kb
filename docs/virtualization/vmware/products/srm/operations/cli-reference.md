---
tags:
  - operations
  - srm
  - vmware
description: "Why this page has no commands that control recovery plans, and which safe steps to use instead."
---
# SRM — CLI Reference

<div class="kb-summary">
Why this page has no commands that control recovery plans, and which safe steps to use instead.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Choose the task" {shape: rectangle}
s2: "Use the linked safe steps" {shape: rectangle}
s3: "Check your exact version" {shape: rectangle}
s4: "Get approval before a live change" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```

## Before you begin

!!! danger "Don't use commands from old versions of this page"
    The old test command **didn't choose Test mode**. Others could start or stop a real
    recovery. None were verified, and some turned off certificate checks.

This page has **no commands that start, stop or clean up a recovery plan**. Use the Site
Recovery interface:

| Task | Use |
|---|---|
| Test a plan | [Safe test steps](procedures.md#safe-recovery-test) |
| Run a real recovery | [Disaster recovery steps](procedures.md#run-a-disaster-recovery-protected-site-down) |
| Check status | [Health checks](health-checks.md) |
| Collect logs | [Diagnostics](../troubleshooting/diagnostics.md#step-2-collect-logs-from-both-sites) |
| Back up the database | [Database backup](backup-restore.md#back-up-the-database). This stops SRM for a while |

## PowerCLI and REST API

Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf) covers the REST API. It also says PowerCLI can be used with SRM, and refers
you to the PowerCLI documentation.

- Use the API documentation for your **exact version**.
- Use an account with the **least access** it needs. Never put passwords or tokens in a
  command or script.
- **Don't turn off certificate checks.** Fix the certificate problem.
- Only use read-only requests to check status. Make sure the results include **every
  expected VM**, and treat an error or empty list as a failed check.
- Don't automate anything that starts, cancels, cleans up or reprotects until your recovery
  team has approved it and tested it **away from production**.

---

## See also

- [SRM — Procedures](../procedures/)
- [SRM — Scripts](../scripts/)
- [SRM — Health Checks](../health-checks/)

## Verify

- You used the steps for your **exact version**
- Every expected VM was checked at **both sites**, and no failed or empty check was treated as healthy
- No test or recovery was started just to check status
