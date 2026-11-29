---
tags:
  - security
  - veeam
description: "Veeam encryption: backup job-level encryption, encryption key management in the Veeam console, tape encryption, and password rotation procedures."
---
# Veeam — Encryption

<div class="kb-summary">
Veeam encryption: backup job-level encryption, encryption key management in the Veeam console, tape encryption, and password rotation procedures.

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*
</div>

```d2
direction: down

immutable_repository_configuration: "Immutable Repository Configuration" {shape: rectangle}

```

## Immutable Repository Configuration

### S3 Object Lock (SOBR Capacity Tier)

- Create the bucket with S3 Object Lock and Versioning enabled, and make sure the bucket **default retention is disabled**
- Enable immutability at the **Bucket** step of the New Object Storage Repository wizard; VBR applies **Compliance** object lock mode to each uploaded object
- Set the immutability period to your requirement; VBR automatically adds Block Generation (10 days, or 30 days for Amazon S3, IBM Cloud, Google Cloud and 11:11 Cloud object storage) — do not pad it manually
- Sources: <https://helpcenter.veeam.com/docs/vbr/userguide/immutability_os_enable.html>, <https://helpcenter.veeam.com/docs/vbr/userguide/hiw_immutability_os.html>, <https://helpcenter.veeam.com/docs/vbr/userguide/block_gen.html>

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Veeam — Hardening](../hardening/)
- [Veeam — Authentication](../authentication/)
- [Veeam — Access Control](../access-control/)
