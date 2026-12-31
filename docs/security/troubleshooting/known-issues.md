---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "Known issues for CyberArk, Venafi and certificates, and the order in which to look when several of them fail together."
---
# Security — Known Issues Reference

<div class="kb-summary">
Known problems, one page for each product.

*Applies to: CyberArk PAM, Venafi TPP and certificates*
</div>

## Before you begin

Several alarms often have **one cause**. An expired certificate can break the login, and then the password change fails too.

## Look in this order

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
t: "1. Clock: is the time\nright everywhere?"
d: "2. DNS: are names found?"
c: "3. Certificates:\nexpired?"
a: "4. Active Directory:\naccount locked?"
p: "5. The product itself"
t -> d -> c -> a -> p
```

| Product | Known issues |
|---|---|
| Certificates | [Certificates](../certificates/troubleshooting/known-issues.md) |
| CyberArk | [CyberArk](../products/cyberark/troubleshooting/known-issues.md) |
| Venafi | [Venafi](../products/venafi/troubleshooting/known-issues.md) |

## See also

- [Security — Troubleshooting](index.md)
