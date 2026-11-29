---
tags:
  - terraform
  - faq
  - operations
description: "Common questions about Terraform operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# Terraform — Frequently Asked Questions

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*

<div class="kb-summary">
Common questions about Terraform operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![Terraform — Frequently Asked Questions](../../../assets/automation-terraform-operations-faq.svg)

## General

**Q: What version of Terraform is recommended for new deployments?**
A: The current Terraform release is 1.17.2 (2026-11-11, per https://github.com/hashicorp/terraform/releases); use a supported 1.x release and pin it with `required_version` (and `.terraform-version` if you use tfenv). Check with `terraform version`.

**Q: How do I check the current Terraform version?**
A: `terraform version`

## Configuration

**Q: What is the default state backend and when should it change?**
A: Local state (`terraform.tfstate`) is the default but unsuitable for teams. Use remote state immediately: S3 (with `use_lockfile = true`) for AWS, Azure Blob for Azure, or HCP Terraform (formerly Terraform Cloud). Never commit `.tfstate` to Git.

**Q: How do I enable state locking to prevent concurrent runs?**
A: For the S3 backend set `use_lockfile = true` (S3 native locking, GA in Terraform 1.11); the `dynamodb_table` argument still works but is deprecated (https://developer.hashicorp.com/terraform/language/backend/s3). For HCP Terraform, locking is built-in. The local backend locks the state file using system APIs (https://developer.hashicorp.com/terraform/language/backend/local).

## Operations

**Q: How do I upgrade Terraform provider versions without disruption?**
A: Update `required_providers` version constraint, run `terraform init -upgrade`, then `terraform plan` to review changes. Test in dev first. Use `~>` constraints: `~> 5.0` allows any 5.x release, `~> 5.0.1` allows only 5.0.x patches (https://developer.hashicorp.com/terraform/language/expressions/version-constraints).

**Q: What is the correct procedure to import an existing resource into Terraform state?**
A: Either add an `import` block with `to = <resource_type>.<name>` and `id = "<provider_id>"` arguments and run `terraform plan`/`apply` (https://developer.hashicorp.com/terraform/language/import), or write the resource block first and run `terraform import <resource_type>.<name> <provider_id>`. Verify with `terraform plan` — it should show no changes if the config matches.

## Troubleshooting

**Q: Plan shows 'Warning: Deprecated attribute'. What does it mean?**
A: A provider attribute has been renamed or removed in a newer version. Update the resource block to use the new attribute name. Check the provider changelog for migration guidance.

**Q: Large plans take too long — where do I start?**
A: Use `-target` to scope applies to specific resources during debugging. Split large monolithic state into smaller workspaces. Use `terraform plan -parallelism=20` (default 10) for faster refreshes.

## Backup and Recovery

**Q: How often should I back up Terraform state?**
A: Remote backends (S3, Azure Blob) support versioning — enable it. For HCP Terraform, state version history is kept automatically. Never rely on local state in production.

**Q: Can I restore a single resource in state without a full restore?**
A: Yes — use `terraform state rm <resource>` to remove a drifted resource, then `terraform import` to re-import the current real-world state. Alternatively, restore a previous state version from S3 versioning.

## See Also

- [Terraform Operations](index.md)
- [Terraform Troubleshooting](../../troubleshooting//)
