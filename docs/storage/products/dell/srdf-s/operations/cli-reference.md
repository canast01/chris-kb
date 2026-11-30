---
tags:
  - dell
  - operations
description: "Read-only SRDF/S queries, what they can miss, and where to find steps for changes."
---
# SRDF/S — CLI Reference

<div class="kb-summary">
Read-only SRDF/S queries, what they can miss, and where to find steps for changes.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Choose a read-only query" {shape: rectangle}
s2: "Check the exact group" {shape: rectangle}
s3: "Read every pair on both arrays" {shape: rectangle}
s4: "Check for missing results" {shape: rectangle}
s5: "Use the safety steps for changes" {shape: rectangle}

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

!!! danger "Don't use commands from old versions of this page"
    Some weren't in Dell's 10.4 SRDF guide, such as `verifylink` and `addpair`. Others could
    overwrite data or let both sites write.

## Read-Only Queries

These formats are in Dell's 10.4 guide. Replace `DgName` or `CgName` with the **exact
approved group**. Check that they work with your version and setup.

```text
symrdf -g DgName query
symrdf -g DgName query -summary
symrdf -cg CgName query
```

A summary can hide the details of one pair. **Read every pair on both arrays.** An error,
empty result or missing pair doesn't mean it's healthy. Don't hide any pairs with filters.

## Check Modes and States

Use the [health checks](health-checks.md#understand-verify) and Dell's full `verify`
command. **Check one mode or state at a time.** If you include several, each device can be in
any of them, so `All devices` **doesn't prove that every pair is synchronous and
`Synchronized`**.

## Don't Treat These as Checks

| Action or option | Risk |
|---|---|
| `ready r1` | Makes R1 ready to its hosts. **It isn't a read-only check** |
| A mode change | Can change how well data is protected, and the app's speed |
| Enabling or disabling consistency | Changes protection for part or all of a group |
| `-force`, `-symforce` or `-noprompt` | Can allow risky actions or skip a final check. Dell says `-symforce` could cause **data loss or corruption**, and isn't recommended except in an emergency |

## Make Changes

There are **no commands for changes here**. Use the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change), Dell's guide and an approved plan
for your exact setup.

---

## See also

- [Srdf S — Procedures](../procedures/)
- [Srdf S — Scripts](../scripts/)
- [Srdf S — Health Checks](../health-checks/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- The app owners have checked their data, and recovery copies are protected
