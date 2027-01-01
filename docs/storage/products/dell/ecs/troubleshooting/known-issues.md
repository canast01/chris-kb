---
description: "ObjectScale (formerly ECS) S3 error codes."
tags:
  - troubleshooting
  - ecs
  - dell
  - known-issues

---
# ObjectScale (formerly ECS) — Known Issues and Error Codes

<div class="kb-summary">
S3 error codes ObjectScale (formerly ECS) returns, from the Data Access Guide, with what they mean and what to check.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Error Codes

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_r: "S3 request"
n_e: "Error code + HTTP status"
n_m: "Meaning"
n_r -> n_e
n_e -> n_m
```

## S3 Error Codes

| Code | HTTP | Meaning |
|---|---|---|
| AccessDenied | 403 | Access denied |
| InvalidAccessKeyId | 403 | The access key ID doesn't exist |
| SignatureDoesNotMatch | 403 | Signature mismatch; check the secret access key and signing method |
| RequestTimeTooSkewed | 403 | Request time is too far from server time |
| NoNamespaceForAnonymousRequest | 403 | No namespace in the request; use a base URL or `x-emc-namespace` |
| BucketAlreadyExists | 409 | Name taken; bucket names are shared by all users of the system |
| BucketNotEmpty | 409 | The bucket isn't empty |
| ObjectUnderRetention | 409 | The object is under retention and can't be deleted or changed |
| AccessModeNotSupported | 409 | The bucket doesn't support file access, or the access mode isn't allowed |
| InvalidBucketState | 409 | Not valid for the bucket's current state |
| TooManyBuckets | 400 | More buckets than allowed |
| VpoolAccessNotAllowed | 400 | The bucket's replication group can't be reached from S3 |
| NoDataStoreForVirtualPool | 404 | No data store for the bucket's replication group |
| MetadataSearchNotEnabled | 405 | Metadata search isn't on for the bucket |
| NotImplemented | 501 | The requested function isn't implemented |
| InsufficientStorage | 507 | Not enough space on disk |
| SlowDown | 503 | Reduce the request rate |
| ServiceUnavailable | 503 | Reduce the request rate |

The full list is in the guide's S3 error codes table. Swift, Atmos, CAS and IAM have their own error tables.

---

## See also

- [Dell ECS — Common Issues](../common-issues/)
- [Dell AIOps — Known Issues](../../dell-aiops/troubleshooting/known-issues.md)
