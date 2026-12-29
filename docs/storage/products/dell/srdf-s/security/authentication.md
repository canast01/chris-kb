---
tags:
  - dell
  - security
description: "How to manage SRDF/S accounts without stopping recovery or monitoring."
---
# SRDF/S — Authentication

<div class="kb-summary">
How to manage SRDF/S accounts without stopping recovery or monitoring.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down
o: "Old login"
u: "Who and what uses it, at BOTH sites?"
n: "New login for each person and tool"
t: "Test tools and emergency access"
r: "Remove the old login"
s: "Stolen? Call security now" {shape: hexagon}
o -> u -> n -> t -> r
o -> s
```

## Before you begin

SRDF details come from Dell's **Solutions Enabler 10.4 SRDF CLI guide (April 2026)**. Get the
guides for your version from the [PowerMax Info Hub](https://www.dell.com/support/kbdoc/en-us/000189115/powermax-info-hub-product-documentation-videos). The rest is general safety
advice. Nothing here was run on real arrays. **SRDF/Metro, Star, Smart DR, cascaded and
concurrent setups can work differently.**

1. Give each person and tool its own account, with only the access it needs.
2. Keep certificate and SSH host key checks on. **Don't put passwords in commands, scripts or
   logs.** Old API examples did this, and turned off certificate checks.
3. If a real password was used that way, contact your security team. They can plan how to
   **change it safely and check the logs**.
4. Before you change a login, find out what uses it at **both sites**. Test monitoring,
   recovery tools and emergency access **without starting an SRDF action**.

A failed sign-in must raise an alert, and **never look healthy**. Follow the [full account
steps](../../srdf-a/security/authentication.md).

---

## See also

- [Srdf S — Access Control](access-control.md)
- [Srdf S — Hardening](hardening.md)
- [Srdf S — Encryption](encryption.md)

## Verify

- Every account has an owner and only the access it needs
- Approved people and tools can sign in, and failures raise an alert
