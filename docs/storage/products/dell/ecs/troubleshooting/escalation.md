---
description: "ObjectScale (formerly ECS) escalation to Dell support."
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5

---
# ObjectScale (formerly ECS) — Escalation

<div class="kb-summary">
When and how to escalate ObjectScale (formerly ECS) problems to Dell: what to collect first, remote support, and recovering deleted data.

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
n_d: "Diagnostics"
n_sr: "Dell service request"
n_r: "Remote support (if allowed)"
n_d -> n_sr
n_sr -> n_r
```

- Earlier versions of this page used an `ecscli` tool and support steps the guide doesn't document.

## Escalate When

- A temporary failed zone doesn't clear, or nodes or disks stay unhealthy.
- `InsufficientStorage`, `SlowDown` or `ServiceUnavailable` errors continue.
- Data was deleted by mistake (the guide points to Dell KB 539120).

## Before Opening a Case

Collect the output from [Diagnostics](diagnostics.md), the S3 error codes with times, and the ECS or
ObjectScale version.

## Remote Support

Remote support uses Secure Remote Services (ESRS); the REST path is `/vdc/callhome/`. If your policy
blocks remote terminals (**Start Remote Terminal** set to **Never Allow**), plan how Dell will get access.
If nodes are locked, the Lock Administrator (`emcsecurity`) unlocks them for the session.

## Verify

- The case has the diagnostics, error codes and version

---

## See also

- [Ecs — Diagnostics](../diagnostics/)
- [Ecs — Common Issues](../common-issues/)
