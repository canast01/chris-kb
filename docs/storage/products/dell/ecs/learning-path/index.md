---
description: "Study path for Dell ECS certification exams."
tags:
  - dell
  - learning-path

---
# ObjectScale (formerly ECS) — Learning Path

<div class="kb-summary">
A study order for Dell's ECS exams (Operate D-ECS-OE-23, Deploy D-ECS-DY-23, Design D-ECS-DS-23), mapped to the pages in this section. The exams test ECS 3.8 and 3.7, before the ObjectScale name.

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
n_a: "How It Works"
n_b: "Access and Security"
n_c: "Operations"
n_d: "Troubleshooting"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- Earlier versions of this page had no exam mapping.

## Exams

| Exam | Version | Domains |
|---|---|---|
| D-ECS-OE-23 Dell ECS Operate 2023 | ECS 3.8 | Overview 22%, Administration 39%, Data Client Access 30%, Integrated Solutions 9% |
| D-ECS-DY-23 Dell ECS Deploy 2023 | ECS 3.8 | Overview 16%, Implementation 36%, Administration 22%, Data Client Access 18%, Integrated Solutions 8% |
| D-ECS-DS-23 Dell ECS Design 2023 | ECS 3.7 | Platform Architecture, Networking, Data Management, Cluster Access, Monitoring and Performance, 20% each |

Each exam is 90 minutes. Weights are from Dell's exam descriptions (learning.dell.com, as of 2023).
Check Dell's site before booking, because exams are retired and replaced.

## Study Order

1. [How It Works](../architecture/how-it-works.md) and [Ports](../architecture/ports.md) (Overview).
2. [Integrations](../architecture/integrations.md) (Data Client Access, Integrated Solutions).
3. [Access Control](../security/access-control.md), [Authentication](../security/authentication.md) and [Encryption](../security/encryption.md).
4. [Procedures](../operations/procedures.md) and [Health Checks](../operations/health-checks.md) (Administration).
5. [Known Issues and Error Codes](../troubleshooting/known-issues.md) and [Diagnostics](../troubleshooting/diagnostics.md).

## Gaps

The Implementation domain (site preparation, operating system install, network separation) and most
Administration topics need Dell's ECS Administration Guide, which this section doesn't cover yet.

---

## See also

- [Ecs — Procedures](../operations/procedures/)
- [Ecs — Common Issues](../troubleshooting/common-issues/)
