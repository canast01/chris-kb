---
description: "ObjectScale (formerly ECS) installation and upgrade notes."
tags:
  - dell
  - operations

---
# ObjectScale (formerly ECS) — Install and Upgrade

<div class="kb-summary">
Installing and upgrading ObjectScale (formerly ECS): Dell installs and upgrades these systems; ECS 3.8.x is the starting point for the software-only move to ObjectScale 4.0.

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
n_a: "ECS 3.8.x"
n_b: "ObjectScale 4.0"
n_a -> n_b: "software-only update"
```

- Earlier versions of this page listed a 3.9 release, wrong release dates and upgrade commands that aren't in Dell's guides.
- Installation and upgrade steps are in Dell's ECS and ObjectScale guides, which weren't available for this page.

## Upgrade Path

| From | To | Note |
|---|---|---|
| ECS 3.8.x | ObjectScale 4.0 | Software-only update, included under ProSupport for ECS (Dell KB 000296965) |

The KB covers ECS 3.8.x. For older releases, check Dell's upgrade documentation.

## Things That Change After an Upgrade

- IAM users can be created only after **every** VDC is upgraded. Legacy users keep working.
- S3 listens on a second data IP (data2) by default from ECS 3.6.1.
- Thales CipherTrust Manager is supported as a key manager from ECS 3.8.
- Cloud DVR is available from ECS 3.6, off until Dell remote support turns it on.

## Before Upgrading

Run the [Health Checks](health-checks.md) and save the output, so you can compare it afterwards.

## Verify

- The health checks match the saved output from before the upgrade

---

## See also

- [Ecs — Procedures](../procedures/)
- [Ecs — Health Checks](../health-checks/)
