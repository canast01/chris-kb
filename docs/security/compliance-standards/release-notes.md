---
tags:
  - security
  - release-notes
description: "Current editions of ISO 27001, PCI DSS, NIST CSF, NIST SP 800-53 and CIS Controls, and the dates when older editions stopped counting."
---
# Compliance Standards — Changes to Know About

<div class="kb-summary">
Which editions are current, and which old ones to stop using. Checked in December 2026.

*Applies to: ISO/IEC 27001:2022, PCI DSS 4.0.1, NIST CSF 2.0, NIST SP 800-53 Rev. 5, CIS Controls 8.1 and SOC 2*
</div>

## Before you begin

Ask your auditor which edition the next audit uses. Then compare it with the edition named in your documents.

## What Changed

```d2
direction: down
a: "Your documents name an edition"
b: "Is it current?" {shape: diamond}
c: "Nothing to do"
d: "Compare old and new"
e: "Change numbers,\nclose new gaps"
a -> b
b -> c: yes
b -> d: no
d -> e
```

| Date | What changed | What to do |
|---|---|---|
| 27 August 2025 | NIST SP 800-53 got release 5.2.0, with changes about software updates | Update your control list if you use it |
| 31 October 2025 | Certificates for ISO/IEC 27001:**2013** stopped being valid | Use the 2022 edition and its numbers |
| 31 March 2025 | The last new rules of PCI DSS 4 became required, such as MFA for all access into the CDE, automatic log reviews and scans with a sign-in | Check that each one is really in place |
| 31 December 2024 | PCI DSS 4.0 was retired | Use 4.0.1 |
| June 2024 | CIS Controls 8.1 came out. Still 18 controls | Stop using the list with 20 controls from version 7 |
| February 2024 | NIST Cybersecurity Framework 2.0 added a sixth function, **Govern** | Add it if your documents list only five |

## Verify

- [ ] Every document names the edition it uses
- [ ] No ISO 27001 control number starts with A.9 to A.18

## See also

- [Compliance Standards](index.md)
- [PCI SSC: PCI DSS 4.0.1](https://blog.pcisecuritystandards.org/just-published-pci-dss-v4-0-1)
- [NIST: SP 800-53 release 5.2.0](https://csrc.nist.gov/news/2025/nist-releases-revision-to-sp-800-53-controls)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
