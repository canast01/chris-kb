---
tags:
  - dell
  - operations
description: "How to avoid false passes and unsafe actions in SRDF/S scripts."
---
# SRDF/S — Scripts

<div class="kb-summary">
How to avoid false passes and unsafe actions in SRDF/S scripts.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Allow only approved read-only actions" {shape: rectangle}
s2: "Check the result code" {shape: rectangle}
s3: "Compare every pair" {shape: rectangle}
s4: "Report missing data as unknown" {shape: rectangle}
s5: "Test every kind of failure" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

!!! danger "Don't use scripts from old versions of this page"
    There are no tested automation scripts here. **Don't automate SRDF changes with examples
    from this site.**

## Make Checks Safe

1. Only use read-only actions, and allow **only the ones you've approved**. Don't just block
   a list of risky commands. `ready r1` can look harmless, but **it changes R1's state**.
2. Save each command's result code **before** you filter its output. Report a failed, empty
   or partial query as **unknown**.
3. Compare every pair with an approved list. **Don't count matching words.**
4. Check the mode and state separately, and **one value at a time**. `Suspended` must never
   count as healthy.
5. Check both arrays. If one can't be reached, **don't report an overall pass**.
6. On a test system, test a failed sign-in, a lost connection, missing pairs, the wrong mode
   and every pair being unhealthy.

Use the [read-only query](health-checks.md#query-an-srdfs-group) as a starting point. It
shows the results, but **doesn't decide whether they're healthy**. Use the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) for changes.

---

## See also

- [Srdf S — Procedures](../procedures/)
- [Srdf S — CLI Reference](../cli-reference/)
- [Srdf S — Health Checks](../health-checks/)

## Verify

- Failed, empty and partial results never pass
- A missing pair, wrong mode or wrong state is always reported
- The script can't change replication
