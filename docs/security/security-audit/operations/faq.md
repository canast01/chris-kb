---
tags:
  - security-audit
  - faq
  - operations
description: "Short answers about audit evidence, repeat findings, disagreeing with an auditor, sampling, and how long to keep audit records and logs."
---
# Security Audit — FAQ

<div class="kb-summary">
Short answers to common questions about security audits.

*Applies to: Internal and external audits*
</div>

## What Do I Do with a Finding?

```d2
direction: down
a: "You get a finding"
b: "Are the facts right?" {shape: diamond}
c: "Send proof before\nthe report is final"
d: "Can you fix it in time?" {shape: diamond}
e: "Fix it, and keep proof"
f: "Lower the risk. Ask the risk owner\nto accept it until a date"
a -> b
b -> c: no
b -> d: yes
d -> e: yes
d -> f: no
```

## Findings

### Can I disagree with a finding?

Yes. Send your proof while the report is still a draft. If you still disagree, ask for your answer to be added to the report.

### What is a repeat finding?

The same problem as last time. It usually means that one server was fixed, but not the reason. Look for the cause: a template, a missing step, or nobody responsible.

### Can we fix it while the auditor is still here?

Yes, with a normal change. Tell the auditor, and keep the proof from **before** the fix. Never change or delete records to make them look better.

## Evidence

### How many servers does the auditor look at?

Often a sample. Let the auditor choose it, from a full list that you can prove is complete.

### How do I spend less time on collecting evidence?

Collect the same reports on a schedule, with the date and the source. Keep one list that shows which report proves which rule. Name one contact person for the auditor.

### What must I not send?

Passwords, private keys, or personal data that nobody asked for. Remove them from configuration files first, and use the agreed way to send files.

## Records

### How long do I keep logs and reports?

It depends on your laws, contracts and policy, so ask your compliance team. Two examples for **logs**:

| Rule | Logs |
|---|---|
| PCI DSS 10.5.1 | At least 12 months, with the last three months ready to use |
| CIS Controls 8.10 | At least 90 days |

Audit **reports** can have other rules.

## See also

- [Security Audit](../index.md)
- [Security Audit Procedures](index.md)
- [Compliance Standards](../../compliance-standards/index.md)
