---
description: "How ObjectScale (formerly ECS) organises sites, replication groups, namespaces and buckets."
tags:
  - architecture
  - dell

---
# ObjectScale (formerly ECS) — How It Works

<div class="kb-summary">
How ObjectScale (formerly ECS) organises data: sites are VDCs, replication groups decide where data is copied, namespaces hold tenants, and buckets hold objects that S3, Swift, Atmos and CAS clients reach on their own ports.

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
n_n: "Namespace (tenant)"
n_b: "Bucket"
n_o: "Objects"
n_rg: "Replication group"
n_v1: "VDC 1"
n_v2: "VDC 2"
n_n -> n_b
n_b -> n_o
n_b -> n_rg
n_rg -> n_v1
n_rg -> n_v2
```

## Building Blocks

| Term | Meaning |
|---|---|
| VDC (Virtual Data Center) | One site |
| Replication group | Where a bucket's data is stored and copied across VDCs (REST: `/data/data-service/vpools`) |
| Namespace | A tenant; holds buckets, users and settings such as encryption, compliance and retention policies |
| Bucket | Holds objects; has an owner, ACLs, an optional policy, versioning, lifecycle and retention |
| Object user | A legacy user with S3 secret keys or Swift credentials |
| IAM user, group and role | S3-only identities per namespace, like AWS IAM ([Access Control](../security/access-control.md)) |

## Access During Outage

During a temporary site outage (TSO), Access During Outage (ADO) lets clients keep accessing
data during the outage. ADO is set per namespace (`is_stale_allowed`) or bucket. Turning on ADO
together with Object Lock is allowed only after a system administrator accepts the risk of data loss.

## Protocol Rules

- ECS supports a subset of the S3 API ([Integrations](integrations.md)).
- File-system-enabled buckets: no lifecycle, no bucket policies, no IAM, and `/` is the only list delimiter.
- CAS-enabled buckets: no bucket policies and no IAM.
- IAM applies only to S3; other protocols ignore IAM policies.
- To check whether one object has been copied to other sites, use the S3 request
  `GET /bucket/key?replicationInfo`. Its response has `IndexReplicated` and `ReplicatedDataPercentage`.

---

## See also

- [Ecs — Design Standards](../design-standards/)
- [Ecs — Integrations](../integrations/)
