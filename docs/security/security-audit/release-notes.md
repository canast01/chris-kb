---
tags:
  - security
  - security-audit
description: "Changes that affect security audits: ISO 27001:2022, PCI DSS 4.0.1, CIS Controls 8.1, and shorter lifetimes for public TLS certificates."
---
# Security Audit — Changes to Know About

<div class="kb-summary">
An audit is a process, so it has no versions. This page lists changes to the rules you may be audited against.

*Applies to: ISO 27001, PCI DSS, CIS Controls and public TLS certificates*
</div>

## Before you begin

This isn't a full list. Ask your auditor which version of a standard applies to you.

## The Changes

| Date | What changed | What to do |
|---|---|---|
| June 2024 | CIS Controls 8.1 | Use the current numbers. Accounts are Control 5, access is Control 6, and logs are Control 8 |
| March 31, 2025 | The PCI DSS 4 requirements that had been "best practice" became mandatory | Check that you have proof for them, such as automated log reviews |
| October 31, 2025 | End of the change from ISO 27001:2013 to ISO 27001:2022 | A certificate for the 2013 version is no longer valid |
| March 15, 2026 | New public TLS certificates are valid for at most **200 days** | Check that renewal is automatic |
| March 15, 2027 | The limit goes down to **100 days** | Plan now for certificates you still renew by hand |

The certificate limits are for public certificate authorities. Your own internal one follows your policy.

## Is an Old Checklist Still Right?

```d2
direction: down
a: "Does it name the current\nversion of the standard?" {shape: diamond}
b: "Map it to the new version first"
c: "Do its commands work on\nyour current systems?" {shape: diamond}
d: "Update and test them"
e: "Use it"
a -> b: no
a -> c: yes
b -> c
c -> d: no
c -> e: yes
d -> e
```

## See also

- [Security Audit](index.md)
- [Compliance Standards](../compliance-standards/index.md)
- [CIS Controls](https://www.cisecurity.org/controls)
- [PCI Security Standards Council: document library](https://www.pcisecuritystandards.org/document_library/)
