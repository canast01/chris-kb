---
tags:
  - dell
  - operations
description: "Read-only SRDF/A queries, what they can miss, and where to find steps for changes."
---
# SRDF/A — CLI Reference

<div class="kb-summary">
Read-only SRDF/A queries, what they can miss, and where to find steps for changes.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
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
    Some weren't in Dell's 10.4 guide, such as `queryall`, `showperf`, `verifylink`,
    `addpair` and `-type RDF/A`. Others could overwrite data. Old API examples also turned
    off certificate checks and put a password in a command.

## Read-Only Queries

These formats are in Dell's 10.4 guide. Replace `DgName` or `CgName` with the **exact
approved group**. Check that they work with your version and setup.

```text
symrdf -g DgName query
symrdf -g DgName query -rdfa
symrdf -g DgName query -summary
symrdf -cg CgName query
```

A summary can hide the details of one pair. **Read every pair on both arrays**, and compare
them with your approved list. An error, empty result or missing pair doesn't mean it's
healthy.

## Check a Pair's Status

- With **one** state, `verify` says `All devices`, `Not All devices` or `None of the devices`.
  Only **`All devices`** means every device **in that group** is in that state.
- With **several** states, **each device can be in any of them**. If you include
  `-suspended`, it can say `All devices` when every device is suspended.
- `verify -consistent` can miss changes that R1 still needs from R2.
- `verify -consistent -noinvalids` also checks for invalid tracks on R1 and R2.

Get the full command and its result rules from Dell's guide. Then follow the [health
checks](health-checks.md#run-this-routine). **None of these show which copy has the right
data.**

## Options That Can Cause Harm

| Option | Risk |
|---|---|
| `-noprompt` | Skips a final check |
| `-force` | Can allow risky actions. With failback and update, it can **overwrite changes on R1** |
| `-symforce` | Dell says it could cause **data loss or corruption**. It isn't recommended except in an emergency |
| `-immediate` | Drops the SRDF/A session without waiting for the cycle. It can leave invalid tracks on **both sides** |

**Don't use these to save time or clear an error.**

## Make Changes

There are **no commands for changes here**. Use the [SRDF safety
steps](procedures.md#before-any-srdf-change), Dell's guide and an approved plan for your
exact setup.

## REST API

Use Dell's API guide for your **exact version**, with trusted certificates and the least
access you need. Don't put passwords in commands. Treat a failed, empty or partial response
as **unknown**.

---

## See also

- [Srdf A — Procedures](../procedures/)
- [Srdf A — Scripts](../scripts/)
- [Srdf A — Health Checks](../health-checks/)

## Verify

- **Every pair** was checked on both arrays, and no check failed or left anything out
- Each host can only write to the right copy
- Invalid tracks were checked on **both sides**
- The app owners have checked their data
