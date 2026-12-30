---
tags:
  - security
  - access-review
description: "Rules about how often user access must be reviewed, from PCI DSS and NIST, with dates."
---
# Access Review — Changes to Know About

<div class="kb-summary">
An access review is a process, so it has no versions. This page lists outside rules that affect how often you do it.

*Applies to: Organizations that follow PCI DSS 4.0.1 or NIST SP 800-53 Revision 5*
</div>

## Before you begin

Ask your compliance team which rules apply to you. Your own policy can be stricter.

## The Rules

| Rule | What it asks for | Since |
|---|---|---|
| PCI DSS 7.2.4 | Review all user accounts and their access at least **every six months**, including vendor accounts. Fix what is wrong. Management confirms the result | Required since March 31, 2025 |
| PCI DSS 7.2.5.1 | Review application and system accounts regularly. Your own risk analysis sets how often | Required since March 31, 2025 |
| NIST SP 800-53 AC-2 | Review accounts. Your organization sets how often | Revision 5, September 2020 |
| NIST SP 800-53 AC-6(7) | Review the privileges of the roles you choose, and remove those that aren't needed | Revision 5, September 2020 |

## Which Rule Applies?

```d2
direction: down
a: "Does the system handle card payments?" {shape: diamond}
b: "User accounts:\nat least every six months"
c: "System accounts:\nas your risk analysis says"
d: "Do you follow NIST SP 800-53?" {shape: diamond}
e: "Use the dates your organization set"
f: "Use your own security policy"
a -> b: yes
a -> c: yes
a -> d: no
d -> e: yes
d -> f: no
```

## See also

- [Access Review](index.md)
- [Access Review Procedures](operations/index.md)
- [PCI SSC: document library](https://www.pcisecuritystandards.org/document_library/)
- [NIST SP 800-53 Revision 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final)
