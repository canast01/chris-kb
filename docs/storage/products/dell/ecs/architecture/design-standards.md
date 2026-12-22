---
description: "ObjectScale (formerly ECS) design decisions to make before go-live."
tags:
  - architecture
  - dell

---
# ObjectScale (formerly ECS) — Design Standards

<div class="kb-summary">
Design rules for ObjectScale (formerly ECS) that the Data Access Guide makes hard to change later: compliance is set when a namespace is created, IAM needs every VDC upgraded, and file system buckets lose S3 features.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Before you begin

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```mermaid
flowchart LR
    D["Decide per namespace"] --> C["Compliance?"]
    D --> E["Encryption?"]
    D --> A["ADO and Object Lock?"]
```

- Earlier versions of this page listed a 3.9 release and standards the guide doesn't support.

## Decide Before Creating a Namespace

| Decision | Why it matters |
|---|---|
| Compliance | Only at namespace creation; can't be turned off; every bucket then needs retention greater than zero |
| Encryption | Set per namespace (`is_encryption_enabled`); see [Encryption](../security/encryption.md) |
| Replication group | The namespace default (`default_data_services_vpool`) decides where data lives |
| ADO with Object Lock | Allowed only after an administrator accepts the data-loss risk during a site outage |

## Decide Per Bucket

- File system access (NFS/HDFS) removes lifecycle, bucket policies and IAM. Keep S3-only data in
  separate buckets.
- Use versioning with lifecycle expiration to keep deleted data for a period. Lifecycle supports
  expiration only, and at most 1,000 rules per bucket.
- Retention set by ECS must not be longer than the retention your application sets. A longer ECS
  retention causes application errors.

## Users

- Use IAM users and roles for new S3 applications once every VDC is upgraded. Legacy object users keep working unchanged.

---

## See also

- [Ecs — How It Works](../how-it-works/)
- [Ecs — Integrations](../integrations/)
