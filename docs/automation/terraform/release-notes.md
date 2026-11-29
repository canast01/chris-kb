---
tags:
  - terraform
description: "Version history and release notes for Terraform."
---
# Terraform — Release Notes

*Applies to: Terraform CLI 1.10–1.17 (current: 1.17.2, released 2026-11-11)*

<div class="kb-summary">
Version history and release notes for Terraform.
</div>

![Release Notes](../../assets/terraform-release-notes.svg)

## Version History

Source: [hashicorp/terraform GitHub releases](https://github.com/hashicorp/terraform/releases) (dates are the GitHub release publication dates, UTC). Current release: **1.17.2**.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 1.17 | 2026-10-21 | Variables and locals in provider requirements; `-minimal-refresh` plan option; Terraform Policy (`-policies`) GA | Latest patch 1.17.2 (2026-11-11); [release notes](https://github.com/hashicorp/terraform/releases/tag/v1.17.0) |
| 1.16 | 2026-08-26 | `import` blocks inside modules; `terraform_data` `store` block for ephemeral/sensitive values | Latest patch 1.16.7 (2026-10-22); [release notes](https://github.com/hashicorp/terraform/releases/tag/v1.16.0) |
| 1.15 | 2026-04-29 | `deprecated` attribute on variables/outputs; `validate` checks the `backend` block; variables and locals in module `source`/`version`; `convert` function | Latest patch 1.15.9 (2026-08-19); [release notes](https://github.com/hashicorp/terraform/releases/tag/v1.15.0) |
| 1.14 | 2025-11-19 | List resources (`*.tfquery.hcl`) and `terraform query`; provider-defined `action` blocks | Latest patch 1.14.9 (2026-04-20); [release notes](https://github.com/hashicorp/terraform/releases/tag/v1.14.0) |
| 1.13 | 2025-08-20 | `terraform stacks` CLI command | Latest patch 1.13.5 (2025-11-05); [release notes](https://github.com/hashicorp/terraform/releases/tag/v1.13.0) |
| 1.12 | 2025-05-14 | OCI Object Storage backend | Latest patch 1.12.2 (2025-06-11); [release notes](https://github.com/hashicorp/terraform/releases/tag/v1.12.0) |
| 1.11 | 2025-02-27 | Write-only attributes; S3 native state locking (`use_lockfile`) GA, DynamoDB locking arguments deprecated; `terraform test -junit-xml` GA | Latest patch 1.11.4 (2025-04-09); [release notes](https://github.com/hashicorp/terraform/releases/tag/v1.11.0) |
| 1.10 | 2024-11-27 | Ephemeral resources and ephemeral input variables/outputs | Latest patch 1.10.5 (2025-01-22); [release notes](https://github.com/hashicorp/terraform/releases/tag/v1.10.0) |

## Key Terminology

**Major Version**
: A release containing significant new features or architectural changes; may require additional planning and testing.

**Patch Release**
: A targeted fix release that addresses bugs or security issues within a major/minor version.

**EOL (End of Life)**
: Date after which the vendor no longer provides updates, security patches, or technical support.

**Upgrade Path**
: The supported sequence of versions a system must traverse to reach a target version (some versions cannot be skipped).

## Upgrade Path

Review the vendor's official upgrade documentation and compatibility matrix before beginning any version change. Validate that all dependent components (OS, drivers, integration plugins) support the target version. Perform upgrades in a staged approach: dev/test environment first, then production. Capture a snapshot or backup immediately prior to the upgrade window. After the upgrade, run post-validation health checks and confirm all services are operating normally.
