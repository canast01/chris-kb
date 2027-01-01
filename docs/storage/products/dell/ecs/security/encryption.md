---
description: "ObjectScale (formerly ECS) encryption and external key managers."
tags:
  - dell
  - security

---
# ObjectScale (formerly ECS) — Encryption

<div class="kb-summary">
Data at rest encryption in ObjectScale (formerly ECS): turned on per namespace, with keys held by ECS or by an external key manager (IBM SKLM, SafeNet/Gemalto KeySecure or Thales CipherTrust Manager on ECS 3.8).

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
n_e: "Key manager"
n_c: "Control key"
n_n: "Namespace key"
n_b: "Bucket key"
n_o: "Object key"
n_e -> n_c
n_c -> n_n
n_n -> n_b
n_b -> n_o
```

- Earlier versions of this page used an `ecscli` tool and key manager details the guide doesn't support.

## Turning It On

Encryption is set per namespace (`is_encryption_enabled` when the namespace is created). The REST path
`/feature/ServerSideEncryption` returns the details of the encryption feature.

## External Key Managers

| Key manager | ECS 3.5 | 3.6 | 3.7 | 3.8 |
|---|---|---|---|---|
| IBM Secure Key Lifecycle Manager 3.0 | Yes | Yes | Yes | Yes |
| Gemalto (SafeNet) KeySecure | Yes | Yes | Yes | Yes |
| SafeNet KeySecure 8.11, client certificate authentication only | No | Yes | Yes | Yes |
| Thales CipherTrust Manager 2.5.2 | No | No | No | Yes |

Dell recommends moving from KeySecure to CipherTrust Manager on ECS 3.8; the guide has the migration steps.

## Key Hierarchy

The control key is held by the external key manager. ECS derives a virtual control key from it, which is
never written to disk. That protects one key per namespace, which protects one key per bucket. Each object
has its own key, protected by a virtual bucket key that is also never written to disk.

## In Transit

Use the HTTPS ports: 9021 (S3), 9023 (Atmos), 9025 (Swift) and 4443 (management).

---

## See also

- [Ecs — Hardening](../hardening/)
- [Ecs — Authentication](../authentication/)
- [Ecs — Access Control](../access-control/)
