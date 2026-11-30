---
tags:
  - operations
  - srm
  - vmware
description: "There are no tested SRM scripts here. This page explains how to review a script before you use one."
---
# SRM — Scripts

<div class="kb-summary">
There are no tested SRM scripts here. This page explains how to review a script before you use one.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Find everything it can change" {shape: rectangle}
s2: "Check how it handles errors" {shape: rectangle}
s3: "Test it away from production" {shape: rectangle}
s4: "Get it approved" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```

## Before you begin

!!! danger "There are no tested SRM scripts here"
    Don't use a script that starts, cancels, cleans up or reprotects unless your recovery
    team has reviewed it and tested it **away from production**.

For routine checks, use the [health checks](health-checks.md). For custom steps in a
recovery plan, use the [custom step rules](procedures.md#add-custom-steps-to-a-recovery-plan).

## Review a Script

1. Find out **everything** it can change, where it runs and which account it uses.
2. Check the API documentation for your **exact version**.
3. Make sure it stops and reports a failure if there's an error, a missing VM or an empty
   result. **No output must never mean healthy.**
4. Check that it uses trusted certificates and gets passwords from a secure place.
5. For custom steps, make sure it **does nothing** unless it's certain that this is a real
   recovery. A test can run it too.
6. Think about what happens if it runs twice, stops halfway or runs at the other site.
7. Test it away from production. Get it approved, and review it again after every upgrade
   or reprotect.

---

## See also

- [SRM — CLI Reference](../cli-reference/)
- [SRM — Procedures](../procedures/)

## Verify

- You used the steps for your **exact version**
- Every expected VM was checked at **both sites**, and no failed or empty check was treated as healthy
- No test or recovery was started just to check status
