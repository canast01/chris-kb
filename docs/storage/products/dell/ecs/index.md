---
description: "Dell ObjectScale (formerly ECS) object storage: protocols, versions and where each topic is covered."
tags:
  - dell

---
# ObjectScale (formerly ECS) — Overview

<div class="kb-summary">
Dell ObjectScale (formerly ECS) is Dell's software-defined object storage: S3, Swift, Atmos, CAS and NFS/HDFS access to namespaces and buckets spread over one or more sites. ObjectScale 4.0 is the next release after ECS 3.8.x.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Overview

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_c: "S3 / Swift / Atmos / CAS clients"
n_v: "VDC (site)"
n_rg: "Replication group"
n_b: "Namespaces and buckets"
n_c -> n_v
n_v -> n_rg
n_rg -> n_b
```

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="architecture/">
  <strong>Architecture</strong>
  <span>How it works, integrations, and design standards.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>CLI reference, health checks, procedures, lifecycle, backup, and scripts.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Authentication, access control, encryption, and hardening.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Common issues, diagnostics, and escalation.</span>
</a>

</div>

## Name and Versions

Dell renamed ECS to **ObjectScale** with ObjectScale 4.0 (Dell KB 000296965). Dell describes 4.0 as a
software-only update for ECS 3.8.x systems, included under ProSupport for ECS. The user interface, workflows,
automation and APIs carry forward, so most ECS 3.8 knowledge still applies. The Dell exams in the
[Learning Path](learning-path/index.md) still test ECS 3.8.

## Ports

| Service | HTTP | HTTPS |
|---|---|---|
| S3 | 9020 | 9021 |
| Atmos | 9022 | 9023 |
| Swift | 9024 | 9025 |
| Management REST API | — | 4443 |

See [Ports](architecture/ports.md) for details.

## Where to Start

| Task | Page |
|---|---|
| Understand namespaces, buckets, VDCs and replication groups | [How It Works](architecture/how-it-works.md) |
| Daily checks through the Management REST API | [Health Checks](operations/health-checks.md) |
| Users, IAM and secret keys | [Access Control](security/access-control.md) |
| S3 error codes | [Known Issues and Error Codes](troubleshooting/known-issues.md) |
