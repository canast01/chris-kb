---
tags:
  - security
  - compliance-standards
search:
  boost: 1.5
description: "What ISO 27001:2022, PCI DSS 4.0.1, NIST CSF 2.0, CIS Controls 8.1 and SOC 2 ask from an infrastructure team, with current control numbers."
---
# Compliance Standards

<div class="kb-summary">
What the common security standards ask from an infrastructure team, and what proof they want. The steps are in Procedures.

*Applies to: ISO/IEC 27001:2022, PCI DSS 4.0.1, NIST CSF 2.0, NIST SP 800-53 Rev. 5, CIS Controls 8.1 and SOC 2*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="operations/"><strong>Procedures</strong><span>Check settings, collect proof, handle exceptions, prepare for an audit.</span></a>
<a class="kb-card" href="operations/faq/"><strong>FAQ</strong><span>Which standard applies, how long to keep proof, and missing proof.</span></a>
<a class="kb-card" href="release-notes/"><strong>Changes to Know About</strong><span>Old editions that no longer count.</span></a>
</div>

## One Control, Many Standards

```d2
direction: down
a: "What you do,\nfor example MFA for admins"
b: "Proof that it works"
c: "ISO 27001\nA.8.2, A.8.5"
d: "PCI DSS\n8.4"
e: "CIS Controls\n6.5"
f: "NIST CSF\nPR.AA"
a -> b
b -> c
b -> d
b -> e
b -> f
```

Do the work once, and use the proof for each standard.

## Which Is Which?

| Name | What it is | Do you have to? |
|---|---|---|
| **ISO/IEC 27001:2022** | Standard for managing information security. You can be certified | If customers or contracts ask |
| **PCI DSS 4.0.1** | Rules for payment card data | Yes, if you store, process or send card data, or can affect its security |
| **SOC 2** | A report by an independent accountant about your controls. **Not a certificate** | If customers ask, mostly in the US |
| **NIST CSF 2.0** | Framework with six functions: **Govern**, Identify, Protect, Detect, Respond, Recover | Voluntary for most |
| **NIST SP 800-53 Rev. 5** | Large list of controls | US federal systems |
| **CIS Controls 8.1** | 18 practical controls in order of importance | Voluntary. A good place to start |
| **GDPR, NIS2, DORA, HIPAA** | Laws, not standards | If they cover you. Ask legal |

A standard shows a minimum on the day of the audit. Being compliant isn't the same as being secure.

## ISO 27001:2022 for Infrastructure

Annex A has 93 controls in four groups: organizational (A.5), people (A.6), physical (A.7) and technological (A.8). **Numbers such as A.9, A.12 or A.18 come from the withdrawn 2013 edition.**

| Topic | Controls |
|---|---|
| List of systems and owners | A.5.9 |
| Access, accounts and access rights | A.5.15 to A.5.18 |
| Admin rights and secure sign-in | A.8.2, A.8.5 |
| Incidents and evidence | A.5.24 to A.5.28 |
| Continuity | A.5.29, A.5.30 |
| Malware, weaknesses, settings | A.8.7, A.8.8, A.8.9 |
| Backup | A.8.13 |
| Logs and monitoring | A.8.15, A.8.16 |
| Networks | A.8.20 to A.8.22 |
| Encryption | A.8.24 |
| Changes | A.8.32 |

You don't have to use all 93. Your *Statement of Applicability* says which ones you use and why.

## PCI DSS 4.0.1 for Infrastructure

CDE means *cardholder data environment*: the systems with card data, and those connected to them.

| Requirement | What it asks |
|---|---|
| 1 | Control traffic to and from the CDE |
| 2 | No vendor default passwords, secure settings |
| 6.3.3 | Critical updates within **one month** of release. Others in the time **you** set, based on risk |
| 7.2.4 | Review user access at least every six months |
| 8.4.2 | MFA for **all** non-console access into the CDE, not only for admins. There are a few exceptions |
| 10.4.1, 10.5.1 | Review important logs daily, with automatic tools. Keep logs for 12 months, with the last three ready to use |
| 11.3 | Internal and external scans at least every three months. The external ones by an approved vendor (ASV) |
| 11.4 | Penetration tests at least every 12 months, and after big changes |
| 12.5.2 | Confirm what is in scope at least every 12 months |

Service providers have extra and stricter rules.

## CIS Controls 8.1

Start with *Implementation Group 1*, the basic set for everyone.

| | | |
|---|---|---|
| 1 Devices | 7 Vulnerabilities | 13 Network monitoring |
| 2 Software | 8 Audit logs | 14 Training |
| 3 Data protection | 9 Mail and browser | 15 Service providers |
| 4 Secure settings | 10 Malware | 16 Application security |
| 5 Accounts | 11 Data recovery | 17 Incident response |
| 6 Access | 12 Network devices | 18 Penetration tests |

The older list with 20 controls, split into *Basic* and *Foundational*, is version 7.

## What Counts as Proof?

| Topic | Good proof | Weak proof |
|---|---|---|
| Updates | Scan before and after, with the full list of systems | A list of installed updates from one server |
| Access review | Who decided what and when, **and** the access that was removed | A signed list without changes |
| MFA | The policy, its exceptions, and sign-ins that show it | A screenshot of one user |
| Backup | A restore test with date, time needed and result | "Job successful" |
| Logs | The retention setting, and a search for an old event | The setting alone |
| Changes | Several tickets chosen by the auditor | One ticket chosen by you |

## See also

- [Compliance Procedures](operations/index.md)
- [Security Audit](../security-audit/index.md)
- [How Fast to Fix](../vulnerability-management/index.md#how-fast-to-fix)
- [PCI document library](https://www.pcisecuritystandards.org/document_library/)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
- [CIS Controls list](https://www.cisecurity.org/controls/cis-controls-list)
