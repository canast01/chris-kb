---
tags:
  - dell
  - security
description: "How to protect SRDF/A management and spot risky changes quickly."
---
# SRDF/A — Hardening

<div class="kb-summary">
How to protect SRDF/A management and spot risky changes quickly.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down
n: "Only the network access you need"
m: "Management servers, kept updated"
j: "Scripts and jobs: reviewed"
s: "SRDF" {shape: cylinder}
g: "Separate, protected log system"
w: "Alert: changes AND missing data" {shape: hexagon}
n -> m -> s
j -> s
m -> g
s -> g
g -> w
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

## Protect Management Systems

1. Limit access to Solutions Enabler and Unisphere servers. Keep them updated, using Dell's
   compatibility and upgrade guides.
2. Only allow the network connections you need. Find out what uses an old rule **before you
   remove it**.
3. Use separate read and change access. Follow the [access rules](access-control.md).
4. Review every script and scheduled job that can run SRDF actions. Remove options that skip
   prompts or use force, but first **check what the job does and plan a safe replacement**.
5. Protect recovery copies. Make sure one stolen account **can't delete them all**.

## Watch for Risky Changes

- Send logs to a separate, protected system. Set the clocks correctly on every system.
- Alert on changes to SRDF actions, pairs, roles, access, consistency and host masking.
- Also alert on **failed checks, missing pairs and logs that stop arriving**.
- Use a safe test event to check that alerts reach the right people. **Don't change
  replication to test an alert.**

---

## See also

- [Srdf A — Authentication](authentication.md)
- [Srdf A — Access Control](access-control.md)
- [Srdf A — Encryption](encryption.md)

## Verify

- Only approved people and tools can make changes
- Alerts for risky changes **and missing data** reach the right people
- Recovery copies and emergency access are protected
