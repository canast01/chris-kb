---
tags:
  - compliance-standards
  - faq
  - operations
description: "Short answers about which standards apply, how often to audit, how long to keep proof, missing proof, new systems and automatic checks."
---
# Compliance Standards — FAQ

<div class="kb-summary">
Short answers to common questions about security standards and audits.

*Applies to: ISO/IEC 27001:2022, PCI DSS 4.0.1, NIST CSF 2.0, NIST SP 800-53 Rev. 5, CIS Controls 8.1 and SOC 2*
</div>

## Basics

### Which standards apply to us?

```d2
direction: down
a: "Do you handle payment cards?" {shape: diamond}
b: "PCI DSS"
c: "Does a law cover you?\nAsk legal" {shape: diamond}
d: "GDPR, NIS2, DORA, HIPAA ..."
e: "Do customers ask for proof?" {shape: diamond}
f: "ISO 27001 certificate\nor SOC 2 report"
g: "Start with CIS Controls,\nImplementation Group 1"
a -> b: yes
a -> c: next
c -> d: yes
c -> e: next
e -> f: yes
e -> g: no
```

More than one can apply.

### ISO 27001 or SOC 2?

ISO 27001 gives a **certificate** for how you manage security. SOC 2 gives a **report** by an accountant. Type 1 looks at one day, and Type 2 shows whether the controls worked over a period. Ask your customers which one they want.

### Our documents say A.9 and A.12. Is that wrong?

Those numbers are from ISO 27001:2013. Certificates for that edition ended by 31 October 2025. Change them to the 2022 numbers in [this table](../index.md#iso-270012022-for-infrastructure).

## How Often?

### How often does ISO 27001 want an internal audit?

"At planned intervals". The standard gives no number. Most do one a year, and look at risky areas more often. Follow what your own plan says, because the auditor checks exactly that.

### Do we have to check every control each month?

No. Choose by risk. Things that change daily, such as admin accounts, need more attention than a policy.

## Proof

### How long do we keep proof?

There is no single answer. Ask legal and your auditor.

| Rule | What it says |
|---|---|
| PCI DSS 10.5.1 | **Logs** for 12 months, with the last three ready to use |
| ISO 27001 | No fixed time. You set it. Keeping proof for the three-year certificate cycle is practical |
| US seven-year rule (17 CFR 210.2-06) | Applies to the **accountants** who audit listed companies. Your own time can come from other rules |
| HIPAA Security Rule | Required documents for six years |
| GDPR | Personal data no longer than needed |

### We forgot to collect proof. Can we do it now?

You can still get **real** old records: logs, tickets, mails and backup reports with their original dates. That's fine, so tell the auditor when you exported them. You can't do a review today and date it last March. If a check wasn't done, say so, do it now, and explain how you'll stop it from happening again.

### A control says "evidence overdue". Is it serious?

First find out if only the **file** is missing, or if the **work** wasn't done. The second is the real problem.

## Work

### There are too many findings. Where do we start?

Combine findings with the same cause. Then fix what attackers can reach and what protects important data. Don't hide accepted risks: keep them visible with an end date.

### A new server arrives. What do we do?

Decide which data it will hold, name an owner, add it to the inventory, harden it, connect it to logs, backup, updates and scans, and check it **before** it goes live. A new system can also change the scope of PCI DSS.

### Can a tool check this all the time?

Partly. For cloud systems, Microsoft Defender for Cloud and AWS Security Hub compare settings with standards. For your own servers, use a scanner or CIS-CAT. No tool can see whether people follow a process, and a green dashboard isn't a certificate.

## See also

- [Compliance Standards](../index.md)
- [Compliance Procedures](index.md)
- [Security Audit FAQ](../../security-audit/operations/faq.md)
- [17 CFR 210.2-06](https://www.ecfr.gov/current/title-17/section-210.2-06)
- [Microsoft: regulatory compliance dashboard](https://learn.microsoft.com/azure/defender-for-cloud/regulatory-compliance-dashboard)
