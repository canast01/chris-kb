---
tags:
  - certifications
description: "Storage vendor certification tracks: NetApp NCDA and NCIE, Everpure FlashArray exams with codes and prices, and Dell exam codes."
---
# Storage Vendor Tracks

<div class="kb-summary">
The exams of three storage vendors, and how sure we are about each code.

*Applies to: Storage certifications, checked on 2026-12-31*
</div>

## How to choose

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
w: "Which system\ndo you work with?"
n: "ONTAP:\nNetApp NCDA"
e: "FlashArray:\nEverpure FASP"
d: "PowerStore, PowerMax,\nPowerScale: Dell"
c: "Check the code on the\nvendor site, then book"
w -> n -> c
w -> e -> c
w -> d -> c
```

## Everpure (Pure Storage)

| Exam | Code | Price | Questions | Time |
|---|---|---|---|---|
| FlashArray Architect Associate | FAAA_004 | 129 USD | 60 | 120 min |
| FlashArray Architect Professional | FAAP_004 | 129 USD | 60 | 120 min |

These numbers come from the official guides. The architect exams are for people who **plan and sell** systems. If you **run** a FlashArray, look at *FlashArray Storage Professional* (FASP). You take the architect exams online, and you book at least 24 hours before.

## NetApp

| Exam | For | Code |
|---|---|---|
| NCDA, Data Administrator ONTAP | People who run ONTAP | NS0-165, *not confirmed* |
| NCIE, Implementation Engineer | People who install SAN or data protection | Changes often, look it up |

The NCDA code comes from training sites, which say it replaced NS0-164. **NetApp's own site couldn't be checked.** Look at the NetApp certification page before you pay.

## Dell

Dell exam codes look like `D-PST-DY-23`: product (PowerStore), task (Deploy) and year. *Operate* is `OE`. Codes from the older system, such as `DES-1221`, have been replaced.

**Dell replaces these codes regularly,** and we couldn't check the current list. Look at `learning.dell.com` before you study.

## SNIA

Older pages list vendor-neutral SNIA exams such as SCSP. **We found no sign that you can still book them.** The free SNIA dictionary is still useful for the words.

Sources: [Architect Associate guide](https://www.everpuredata.com/content/dam/pdf/en/certifications/cf-flasharray-architect-associate-exam-guide.pdf), [Architect Professional guide](https://www.everpuredata.com/content/dam/pdf/en/certifications/cf-flasharray-architect-professional-exam-guide.pdf), [FASP topics](https://support.everpuredata.com/r/certifications/exam-objectives-and-commonly-referenced-documentation-for-the-flasharray-storage-professional-certification), [SNIA dictionary](https://www.snia.org/education/dictionary).
