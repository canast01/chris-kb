---
description: "ObjectScale (formerly ECS) users, IAM, bucket policies and ACLs."
tags:
  - dell
  - security

---
# ObjectScale (formerly ECS) — Access Control

<div class="kb-summary">
Who can do what in ObjectScale (formerly ECS): management users (System and Namespace Administrators), legacy object users with secret keys, and S3-only IAM users, groups and roles with AWS-style policies, bucket policies and ACLs.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Before you begin

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```mermaid
flowchart LR
    M["Management users"] --> P["Portal and REST API"]
    L["Legacy object users"] --> S["S3 / Swift / Atmos / CAS"]
    I["IAM users and roles"] --> S3["S3 only"]
```

- Earlier versions of this page used an `ecscli` tool that isn't in Dell's guide.

## User Types

| Type | Access | Notes |
|---|---|---|
| System Administrator | Portal and Management REST API | Manages every namespace; can create secret keys for any object user |
| Namespace Administrator | Portal and Management REST API | Manages one namespace and its users |
| Lock Administrator (`emcsecurity` user) | Node locking | Locks and unlocks SSH access to nodes |
| Legacy object user | S3, Swift, Atmos, CAS | Uses its own secret key; unchanged by IAM |
| IAM user | S3, IAM and STS APIs, not the portal | Access key ID and secret access key |
| IAM group | — | Holds users; can't contain groups; can't call APIs |
| IAM role | S3 through temporary credentials | Assumed with STS `AssumeRole`, `AssumeRoleWithSAML` |
| Namespace root user | Like the AWS root user | One per namespace |

IAM applies only to S3, isn't enabled on CAS or file-system-enabled buckets, and needs every VDC
upgraded first.

## Policies and ACLs

- IAM users follow AWS-style identity policies, bucket policies and ACLs. Changing them has no effect on legacy users.
- Buckets created by legacy users get a default ACL that gives the namespace account full control,
  so IAM users can reach them once granted permission.
- Bucket policies can't be set on file-system-enabled or CAS-enabled buckets.
- Re-creating an existing bucket as its owner, or as a user with `FULL_CONTROL` or `WRITE_ACP`, returns
  200 OK and **replaces the bucket's ACL** (the owner stays the same). AWS returns 409 for
  `FULL_CONTROL`. Applications that "create the bucket if missing" can therefore reset ACLs.

## Secret Keys

Create keys in the portal (**Manage > Users**, select the object user, **Generate & Add Password** for S3),
or with the REST API `/object/user-secret-keys/{uid}`. To rotate a key, add a second key and set when the first one expires.

## Verify

- Each application uses its own object or IAM user
- No bucket has an ACL that grants more than the application needs

---

## See also

- [Ecs — Authentication](../authentication/)
- [Ecs — Hardening](../hardening/)
- [Ecs — Encryption](../encryption/)
