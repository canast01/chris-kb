---
tags:
  - security
  - terraform
description: "Hardening reference covering Security Scanning Pipeline, Dependency and Provider Security, Hardening Checklist."
---
# Terraform — Hardening

<div class="kb-summary">
Hardening reference covering Security Scanning Pipeline, Dependency and Provider Security, Hardening Checklist.

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*
</div>

```d2
direction: down

security_scanning_pipeline: "Security Scanning Pipeline" {shape: rectangle}
dependency_and_provider_security: "Dependency and Provider Security" {shape: rectangle}
hardening_checklist: "Hardening Checklist" {shape: rectangle}

security_scanning_pipeline -> dependency_and_provider_security: hardens
dependency_and_provider_security -> hardening_checklist: hardens
```

## Before you begin

- **Access:** Provider credentials configured (env vars or credential files; `terraform login` only stores an HCP Terraform / Terraform Enterprise API token)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Security Scanning Pipeline

!!! warning "Diagram removed: don't use old copies"
    The diagram that was here had lost some of its labels or arrows, so it could be misleading. **Don't use saved or printed copies of it to plan or make changes.** Check the vendor's guide for your exact version instead.

## Dependency and Provider Security

```bash
# Lock provider versions to prevent unexpected upgrades
terraform providers lock

# Review the lock file for unexpected version changes
git diff .terraform.lock.hcl

# Verify provider checksums after init
cat .terraform.lock.hcl | grep -A5 "provider"
```

```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/providers/lock
providers lock reports what it fetched and whether each package was signed, then updates .terraform.lock.hcl; each lock entry lists version, constraints and hashes.
```

```hcl
# versions.tf — use version constraints to limit provider versions
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"   # allows any 5.x (5.0 and later minor releases), not 6.0
    }
  }
  required_version = ">= 1.5.0"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Failed to lock provider versions` | Run `terraform init` first to download providers before attempting to lock versions. |
    | `fatal: pathspec '.terraform.lock.hcl' did not match any files` | Execute `terraform init` to generate the lock file before running `git diff`. |
## Hardening Checklist

| Area | Practice |
|---|---|
| Static analysis | Run `trivy config .` (tfsec's successor, per https://github.com/aquasecurity/tfsec), `tfsec` or `checkov` in CI before every plan |
| Policy enforcement | Use Sentinel or OPA to enforce tagging and compliance rules |
| Provider versions | Lock with `terraform providers lock`; review changes in PRs |
| Sensitive outputs | Mark with `sensitive = true`; review plan output for exposed secrets |
| State access | Restrict state bucket to the Terraform automation role |
| `.gitignore` | Exclude `*.tfvars`, `*.tfstate`, `*.tfstate.backup`, `.terraform/` |
| Code review | All Terraform PRs reviewed before apply; plan output included |
| Audit logs | Enable CloudTrail / Azure Monitor for all provider API calls |

---

## See also

- [Terraform — Authentication](../authentication/)
- [Terraform — Access Control](../access-control/)
- [Terraform — Encryption](../encryption/)
