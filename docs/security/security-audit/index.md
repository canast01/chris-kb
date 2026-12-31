---
tags:
  - security
  - security-audit
search:
  boost: 1.5
description: "What to check in an infrastructure security audit, how often, what counts as evidence, and how findings are followed until they are fixed."
---
# Security Audit

<div class="kb-summary">
A security audit compares how systems are set up with how they should be, and follows each problem until it is fixed. The steps are in Procedures.

*Applies to: Internal audits of Windows, Linux, VMware and network systems*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="operations/"><strong>Procedures</strong><span>Check servers, firewall rules, admin accounts, certificates and changed files.</span></a>
<a class="kb-card" href="operations/faq/"><strong>FAQ</strong><span>Evidence, repeat findings, disagreements and how long to keep records.</span></a>
<a class="kb-card" href="release-notes/"><strong>Changes to Know About</strong><span>ISO 27001, PCI DSS, CIS Controls and shorter certificate lifetimes.</span></a>
</div>

## How an Audit Works

```d2
direction: down
a: "1. Agree what to check,\nand against which standard"
b: "2. Collect evidence, read-only"
c: "Does it match the standard?" {shape: diamond}
d: "Record it as passed"
e: "3. Write a finding,\nwith an owner and a date"
f: "4. Owner fixes it, or the risk\nis accepted with an end date"
g: "5. Check again. Is it fixed?" {shape: diamond}
h: "Close the finding"
a -> b
b -> c
c -> d: yes
c -> e: no
e -> f
f -> g
g -> h: yes
g -> f: no
```

## Before the First Check

Write down:

- **What is included, and what isn't:** systems, sites and dates
- **The standard:** for example your own build standard, CIS Benchmarks, ISO 27001 or PCI DSS
- **Who checks:** not the person who runs the system
- **Who gets the results:** they show weak points, so keep the list short

## What to Check, and How Often

Your policy, contracts and auditors decide. These are examples:

| Check | Example |
|---|---|
| Admin accounts and access | Every three months. See [Access Review](../access-review/index.md) |
| Server and network settings | Every three months, and after big changes |
| Open vulnerabilities and missing updates | Every month. See [How Fast to Fix](../vulnerability-management/index.md#how-fast-to-fix) |
| Logs: are they complete and kept long enough? | Every month |
| Backups: was a restore really tested? | Twice a year |
| Penetration test, by outside experts | Every year |

## Good Evidence

| Weak | Better |
|---|---|
| "MFA is on" | An export of the policy, its exceptions, and the date |
| A screenshot without a date | Command output with the server name, date and who ran it |
| One server that is correct | A sample chosen by the auditor, or all servers |
| The rule is written down | Proof that it was followed, such as change records |

## A Finding Needs

- What is wrong, and on which systems
- The rule it breaks
- The proof
- What could happen
- The fix, an owner and a date

## See also

- [Security Audit Procedures](operations/index.md)
- [Compliance Standards](../compliance-standards/index.md)
- [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks)
