---
description: "ObjectScale (formerly ECS) frequently asked questions."
tags:
  - dell-ecs
  - faq
  - operations

---
# ObjectScale (formerly ECS) — FAQ

<div class="kb-summary">
Common questions about ObjectScale (formerly ECS): the rename, versions, ports, ecscli, IAM, lifecycle limits and compliance.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Answers

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```mermaid
flowchart LR
    Q["Question"] --> A["Answer"] --> P["Detail page"]
```

### Is ECS now called ObjectScale?

Yes. ObjectScale 4.0 is the next release for ECS 3.8.x systems, as a software-only update (Dell KB 000296965).

### Is there a version 3.9?

No. After ECS 3.8.1 (April 2024) comes ObjectScale 4.0 ([Release Notes](../release-notes.md)).

### Which ports do clients use?

S3 9020/9021, Atmos 9022/9023, Swift 9024/9025 and the Management REST API 4443 ([Ports](../architecture/ports.md)).

### Is there an `ecscli` command?

Not in Dell's Data Access Guide. Use the portal or the Management REST API ([Command Reference](cli-reference.md)).

### Does IAM work for Swift or NFS?

No. IAM applies only to S3, and isn't enabled on CAS or file-system-enabled buckets.

### Can lifecycle rules move data to another tier?

No. ECS supports expiration rules only, up to 1,000 per bucket, and none on file-system-enabled buckets.

### Can I turn on compliance for an existing namespace?

No. Compliance is set when the namespace is created and can't be turned off.
