---
description: "ObjectScale (formerly ECS) data protection and recovery."
tags:
  - dell
  - operations

---
# ObjectScale (formerly ECS) — Data Protection and Recovery

<div class="kb-summary">
How ObjectScale (formerly ECS) protects data: replication groups copy it to other sites, versioning and lifecycle keep old versions, and Object Lock and compliance stop deletion. Recovering accidentally deleted data needs a Dell service request.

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
n_w: "Write"
n_rg: "Replication group"
n_s2: "Other VDCs"
n_v: "Versions"
n_l: "Lifecycle expiry"
n_w -> n_rg
n_rg -> n_s2
n_w -> n_v
n_v -> n_l
```

- Earlier versions of this page used an `ecscli` tool and backup steps that aren't in Dell's guide.

## Protection Options

| Option | Protects against | Set where |
|---|---|---|
| Replication group with more than one VDC | Losing a site | Namespace default or bucket |
| Versioning with lifecycle expiration | Overwrites and deletes, for a set period | Bucket (S3) |
| Object Lock (governance or compliance mode) | Deletes and overwrites until a date; legal hold until removed | Bucket and object (S3) |
| Compliance namespace | Changes to retention | Namespace, at creation |

In governance mode, users with `s3:BypassGovernanceRetention` can shorten retention or delete. In
compliance mode nobody can.

## Check That an Object Reached Other Sites

Send the S3 request `GET /bucket/key?replicationInfo` (for example with `s3curl`). In the response,
`ReplicatedDataPercentage` shows how much of the object's data has been copied, and `IndexReplicated`
whether its index has been.

## Recovering Deleted Data

Open a service request with Dell; the guide points to Dell KB 539120.

## Verify

- Important buckets use a replication group with more than one VDC
- Versioning is on where deletes must be recoverable

---

## See also

- [Ecs — Procedures](../procedures/)
- [Ecs — Health Checks](../health-checks/)
- [Ecs — Common Issues](../../troubleshooting/common-issues/)
