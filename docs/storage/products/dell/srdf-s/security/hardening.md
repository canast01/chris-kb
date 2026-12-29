---
tags:
  - dell
  - security
description: "How to protect SRDF/S management and spot risky changes quickly."
---
# SRDF/S — Hardening

<div class="kb-summary">
How to protect SRDF/S management and spot risky changes quickly.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down
p: "People and jobs"
m: "Management systems"
s: "Pairs, modes, consistency, hosts"
x: "Domino, autolink, link limbo"
a: "Alert on every change" {shape: hexagon}
n: "Alert when checks or logs stop" {shape: hexagon}
p -> m
m -> s
m -> x
s -> a
x -> a
m -> n
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

1. Limit access to management systems, and keep them updated. Find out what uses a network
   rule **before you remove it**.
2. Review every job that can change SRDF. Plan a safe replacement before you remove one.
3. Alert on changes to pairs, modes, consistency, hosts and device states. Include **domino
   mode, autolink recovery and link limbo**.
4. Alert on failed checks, missing pairs and logs that stop arriving.
5. Protect recovery copies. Make sure one stolen account **can't delete them all**.

Use a safe event to test alerts. **Don't change replication or drop a link to test one.**
Follow the [full hardening steps](../../srdf-a/security/hardening.md).

---

## See also

- [Srdf S — Authentication](authentication.md)
- [Srdf S — Access Control](access-control.md)
- [Srdf S — Encryption](encryption.md)

## Verify

- Only approved people and tools can make changes
- Alerts for risky changes **and missing data** reach the right people
