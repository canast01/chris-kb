---
description: "ObjectScale (formerly ECS) client and management ports."
tags:
  - ecs
  - dell
  - object-storage
  - networking
  - firewall
  - ports

---
# ObjectScale (formerly ECS) — Ports

<div class="kb-summary">
Ports clients use to reach ObjectScale (formerly ECS): S3 9020/9021, Atmos 9022/9023, Swift 9024/9025 and the Management REST API on 4443.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Before you begin

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```mermaid
flowchart LR
    C["Clients"] -->|"9020 / 9021"| S["S3"]
    C -->|"9024 / 9025"| W["Swift"]
    A["Admins"] -->|"4443"| M["Management REST API"]
```

- Earlier versions of this page listed ports that the guide doesn't document.

## Client and Management Ports

| Service | HTTP | HTTPS | Source |
|---|---|---|---|
| S3 | 9020 | 9021 | Data Access Guide, S3 chapter |
| Atmos | 9022 | 9023 | Data Access Guide, Atmos chapter |
| Swift | 9024 | 9025 | Data Access Guide, Swift chapter |
| Management REST API | — | 4443 | Data Access Guide, Management REST API chapter |

Prefer the HTTPS ports. Ports between nodes and sites, for NFS and HDFS, and for the web portal are in
other Dell ECS guides, which weren't available for this page.

## Multiple Data IPs

From ECS 3.6.1, S3 can listen on a second data IP (data2) by default. On earlier releases, ask Dell Support.

---

## See also

- [Dell ECS — Architecture](../how-it-works/)
- [Ceph — Ports](../../../ceph/architecture/ports.md)
