---
description: "ObjectScale (formerly ECS) protocol and product integrations."
tags:
  - architecture
  - dell

---
# ObjectScale (formerly ECS) — Integrations

<div class="kb-summary">
What connects to ObjectScale (formerly ECS) according to the Data Access Guide: S3 applications and SDKs, Swift with Keystone, Atmos, CAS, Hadoop through S3A or HDFS, SAML identity providers for IAM, and external key managers for encryption.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Before you begin

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```mermaid
flowchart LR
    A["Apps and SDKs"] --> S["S3"]
    H["Hadoop S3A / HDFS"] --> S
    K["Keystone"] --> W["Swift"]
    E["Key manager"] --> X["Encryption"]
```

- Earlier versions of this page listed a 3.9 release, CloudIQ support and integration details the guide doesn't support.

## Protocols

| Integration | What the guide says |
|---|---|
| S3 applications | A subset of the S3 API. Not supported: bucket tagging, website, logging, notification, requester pays, bucket location, torrents, POST Object, Glacier restore and SELECT Object Content |
| S3 SDKs and tools | AWS Java SDK, the ECS Java SDK and `s3curl` |
| Swift | OpenStack Swift API; v1 and v2 authentication and Keystone v3 integration |
| Atmos | A subset of the Atmos REST API, with subtenants |
| CAS | Centera-style content-addressed storage with retention classes and CAS users |
| Hadoop | S3A, or HDFS on file-system-enabled buckets (`core-site.xml` properties are in the guide's appendix) |
| Cloud DVR | Stores N copies (fanout) of each recording for cable and satellite copyright rules; from ECS 3.6, off by default, enabled by Dell remote support |

## Identity and Keys

| Integration | Detail |
|---|---|
| SAML identity provider | IAM `AssumeRoleWithSAML` ([Authentication](../security/authentication.md)) |
| External key managers | IBM SKLM 3.0, SafeNet/Gemalto KeySecure, Thales CipherTrust Manager 2.5.2 on ECS 3.8 ([Encryption](../security/encryption.md)) |

## Dell Products

The Operate exam also covers Data Domain Cloud Tier, PowerScale CloudPools and NetWorker CloudBoost
with ECS as the object target. The Data Access Guide doesn't describe them; use each product's own
documentation.

---

## See also

- [Ecs — How It Works](../how-it-works/)
- [Ecs — Design Standards](../design-standards/)
