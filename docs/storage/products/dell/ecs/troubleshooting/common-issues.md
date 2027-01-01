---
description: "Common ObjectScale (formerly ECS) problems and fixes."
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5

---
# ObjectScale (formerly ECS) — Common Issues

<div class="kb-summary">
Common ObjectScale (formerly ECS) problems explained by the Data Access Guide: expired tokens, the 100-token limit, namespace errors, clock skew, ACLs reset by bucket re-creation, and S3 features ECS doesn't support.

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
n_s: "Symptom"
n_c: "Cause"
n_f: "Fix"
n_s -> n_c
n_c -> n_f
```

- Earlier versions of this page used an `ecscli` tool and causes the guide doesn't support.

## Issues

| Symptom | Cause | Fix |
|---|---|---|
| Management API returns 401 or redirects to `/login` | Token older than 8 hours or idle for 2 hours | Log in again |
| New logins refused for one user | 100 tokens already open | `GET /logout?force=true` with a valid token, or wait for tokens to expire |
| `NoNamespaceForAnonymousRequest` | ECS can't tell which namespace the request is for | Use a namespace base URL or send `x-emc-namespace` |
| `RequestTimeTooSkewed` | Client clock is too far from the ECS clock | Fix NTP on the client |
| `SignatureDoesNotMatch` with SigV4 | Wrong key or signed headers | Check the access key and secret; the region can be any string |
| Bucket ACL changed unexpectedly | An application re-created the bucket as owner or with `FULL_CONTROL`/`WRITE_ACP`; ECS returns 200 and replaces the ACL | Stop the re-create call, then reset the ACL |
| Requests for bucket tagging, notifications, website, POST Object or Glacier restore fail | Not supported by ECS | Change the application |
| Lifecycle or bucket policy can't be set | Bucket is file-system-enabled (or CAS-enabled, for policies) | Use a separate S3-only bucket |
| IAM policy has no effect | Client uses Swift, Atmos, NFS or CAS, or a legacy user | IAM applies only to IAM users over S3 |
| `ObjectUnderRetention` | Object or bucket retention or Object Lock is active | Wait for retention to end; compliance mode can't be bypassed |
| `InsufficientStorage` (507) | Not enough space on disk | Check capacity ([Health Checks](../operations/health-checks.md)) |

## Verify

- The failing request now succeeds

---

## See also

- [Ecs — Diagnostics](../diagnostics/)
- [Ecs — Escalation](../escalation/)
- [Ecs — Health Checks](../../operations/health-checks/)
