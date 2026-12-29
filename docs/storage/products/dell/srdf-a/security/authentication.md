---
tags:
  - dell
  - security
description: "How to manage the accounts used for SRDF/A without stopping recovery or monitoring."
---
# SRDF/A — Authentication

<div class="kb-summary">
How to manage the accounts used for SRDF/A without stopping recovery or monitoring.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: right
p: "Each person"
t: "Each tool"
v: "Vault: passwords and keys"
m: "Solutions Enabler, Unisphere, API"
a: "Alert" {shape: hexagon}
p -> m: "own account"
t -> v: "gets its key"
t -> m: "own account"
m -> a: "failed sign-in"
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

1. List **every person and tool** that uses Solutions Enabler, Unisphere or an API to manage
   SRDF.
2. Give each one its own account. Use trusted connections, and an approved vault for
   passwords and keys.
3. Keep certificate and SSH host key checks on. Don't put passwords in commands, scripts or
   logs.
4. Before you change a login, find out what uses it, including recovery tools at **both
   sites**. Plan for a failed sign-in.
5. Update and test each one. Check monitoring, recovery tools and emergency access **without
   starting an SRDF action**.
6. Remove the old login only when nothing uses it. **If it may have been stolen, contact
   security straight away.** Don't wait for a normal change.

A failed sign-in must raise an alert. **A tool with no data must report unknown.**

---

## See also

- [Srdf A — Access Control](access-control.md)
- [Srdf A — Hardening](hardening.md)
- [Srdf A — Encryption](encryption.md)

## Verify

- Every account has an owner, and only the access it needs
- People, tools and emergency access can sign in at both sites
- Failed sign-ins raise an alert and never look healthy
