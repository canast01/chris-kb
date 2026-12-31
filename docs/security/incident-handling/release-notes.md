---
tags:
  - security
  - release-notes
description: "NIST SP 800-61 Rev. 3 replaced the old incident guide, and reporting rules such as NIS2, the Cyber Resilience Act and CIRCIA are changing."
---
# Incident Handling — Changes to Know About

<div class="kb-summary">
Changes in guidance and reporting rules that affect your incident plan. Checked in December 2026.

*Applies to: Incident plans in the EU and the US*
</div>

## Before you begin

Find out with legal which rules apply to you. This page helps you ask. It isn't legal advice.

## What Changed

```d2
direction: down
a: "A rule or guide changes"
b: "Does it apply to us?\nAsk legal" {shape: diamond}
c: "Update the plan and\nthe contact list"
d: "Practise it once"
e: "Note why not"
a -> b
b -> c: yes
c -> d
b -> e: no
```

| Date | What changed | What to do |
|---|---|---|
| 3 April 2025 | NIST published SP 800-61 **Rev. 3** and withdrew Rev. 2 from 2012. The four phases are gone. It now follows the six functions of the Cybersecurity Framework 2.0 | Change references to Rev. 2. You may keep your own steps: NIST says to use the model that suits you |
| 11 September 2026 | The EU Cyber Resilience Act's reporting duty began for makers of products with digital parts: first warning within 24 hours | Only if you make or sell such products: ask legal |
| Not final yet | The US rule for critical infrastructure (CIRCIA): 72 hours for an incident, 24 hours for a ransom payment. In mid-December 2026 the final text was still under review | If you may be covered, watch CISA's site |
| Proposal only | The EU Commission proposed 96 hours instead of 72 for GDPR, for high-risk cases only | **Keep using 72 hours** |

## Verify

- [ ] The plan names NIST SP 800-61 Rev. 3, if it names NIST at all
- [ ] Legal has confirmed the list of rules and deadlines this year

## See also

- [Who Must Be Told, and When](index.md#who-must-be-told-and-when)
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
- [CISA: CIRCIA](https://www.cisa.gov/topics/cyber-threats-and-advisories/information-sharing/cyber-incident-reporting-critical-infrastructure-act-2022-circia)
- [NIS2 Directive](https://eur-lex.europa.eu/eli/dir/2022/2555/oj)
