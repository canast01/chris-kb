---
description: "ECS and ObjectScale version history."
tags:
  - dell

---
# ObjectScale (formerly ECS) — Release Notes

<div class="kb-summary">
ECS and ObjectScale versions covered by this section: ECS 3.8 (December 2022), ECS 3.8.1 (April 2024) and the move to ObjectScale 4.0.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Before you begin

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "ECS 3.8\nDec 2022"
n_b: "ECS 3.8.1\nApr 2024"
n_c: "ObjectScale 4.0"
n_a -> n_b
n_b -> n_c
```

- Earlier versions of this page listed a 3.9 release that doesn't exist and wrong dates.

## Versions

| Version | Date | Source |
|---|---|---|
| ECS 3.8 | December 2022 | Data Access Guide revision history |
| ECS 3.8.1 | April 2024 | Data Access Guide revision history |
| ObjectScale 4.0 | By March 2025 | [Dell KB 000296965](https://www.dell.com/support/kbdoc/en-us/000296965/ecs-rebranding-to-objectscale) |

ECS 3.5, 3.6 and 3.7 also appear in the guide's key manager support table. Check Dell's ObjectScale
release notes for later 4.x releases and their dates.

## What Changed in 4.0

Dell KB 000296965 lists better space reclamation and smarter rebalancing when nodes are added. Everything
in ECS rolls forward, including the user interface and APIs.
