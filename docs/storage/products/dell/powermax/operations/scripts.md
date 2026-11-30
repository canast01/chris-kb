---
tags:
  - dell
  - operations
description: "How to avoid false passes and unsafe actions in PowerMax scripts."
---
# PowerMax — Scripts

<div class="kb-summary">
How to avoid false passes and unsafe actions in PowerMax scripts.

*Applies to: PowerMax. Commands are from the Solutions Enabler guides named below. Check your version.*
</div>

```d2
direction: down

s1: "Allow only approved read-only actions" {shape: rectangle}
s2: "Check the result code" {shape: rectangle}
s3: "Compare every item with a list" {shape: rectangle}
s4: "Report missing data as unknown" {shape: rectangle}
s5: "Test every kind of failure" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

The command formats come from Dell's **Solutions Enabler 10.5 array controls guide (November
2026)**. The SnapVX command comes from the **10.0 SnapVX guide**. Get the guides for your
versions from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety advice. **Nothing
here was run on a real array.**

!!! danger "Don't use scripts from old versions of this page"
    In tests with fake commands, the old pre-change and post-change checks **passed when
    their SRDF and alert queries failed**. They also passed when a pair was `Invalid`. The
    daily check passed with a suspended pair, and the SRDF monitor said `OK` for a pair that
    had failed over. **Don't rely on their old results.** If you used one to approve a
    change, check both arrays again.

There are no tested automation scripts here. The old examples also included ways to turn off
certificate checks and put a password in a script. If a real password was used that way,
contact your security team.

## Make Checks Safe

1. Allow **only approved read-only actions**. Don't rely on blocking a list of risky ones.
2. Save each command's result code **before** you filter its output. Report a failed, empty
   or partial query as **unknown**.
3. Never treat **no matching words** as healthy. Compare every director, device, pair and
   host path with an approved list.
4. List the **good** states for each item, and flag anything else. For SRDF, check the mode
   and state separately. **Don't expect SRDF/A and SRDF/S to show the same state.**
5. **A command that runs isn't a health result.** Read what it returned.
6. Keep certificate and SSH host key checks on. Don't put passwords in scripts, commands or
   logs.
7. Never say that a change is **safe** because a script passed.

## Test Before You Use It

On a test system, try each of these. **None of them should pass:**

- A failed sign-in, or a connection that drops partway through
- Empty, partial or unexpected results
- A missing array, pair or device
- Every item being unhealthy, and a state the script doesn't know

Use the [read-only query](health-checks.md#query-an-array) as a starting point. It shows the
results, but **doesn't decide whether they're healthy**. For changes, use the [PowerMax
safety steps](procedures.md#before-any-powermax-change).

---

## See also

- [Powermax — Procedures](../procedures/)
- [Powermax — CLI Reference](../cli-reference/)
- [Powermax — Health Checks](../health-checks/)

## Verify

- Failed, empty and partial results never pass
- Missing items and unknown states are always reported
- The script can't make changes
