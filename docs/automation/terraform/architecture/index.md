---
tags:
  - architecture
  - terraform
description: "Declarative IaC tool with Go provider plugins for 1000+ APIs; single CLI binary drives init/plan/apply/destroy workflow; remote state backend with locking..."
---
# Terraform — Architecture

<div class="kb-summary">
Declarative IaC tool with Go provider plugins for 1000+ APIs; single CLI binary drives init/plan/apply/destroy workflow; remote state backend with locking prevents concurrent mutations; modules package reusable infrastructure components.

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*
</div>

![Terraform — Architecture — Diagram](../../../assets/automation-terraform-architecture-diagram.svg)
![Terraform Architecture](../../../assets/terraform-architecture-overview.svg)

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>CLI workflow, state backend, provider plugins, workspace model, and module registry.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Integration with other platforms and external systems.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Sizing guidelines, design standards, and best practices.</span>
</a>

</div>

## State Backends

| Backend | State storage | Locking mechanism | Best for |
|---|---|---|---|
| S3 | AWS S3 | S3 lock file (`use_lockfile = true`, Terraform 1.11+); DynamoDB locking is deprecated ([S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)) | AWS-primary organisations |
| GCS | Google Cloud Storage | GCS object lock | GCP-primary organisations |
| Azure Blob | Azure Storage Account | Blob lease | Azure-primary organisations |
| HCP Terraform (formerly Terraform Cloud) / Terraform Enterprise | Hosted | Native | Multi-cloud, managed service |

## High-Level Architecture

