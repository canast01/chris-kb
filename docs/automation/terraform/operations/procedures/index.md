---
tags:
  - operations
  - terraform
description: "Terraform operational procedures — standard apply workflow, plan and apply strategies, change readiness, workspace management, state operations, incident..."
---
# Terraform — Procedures

<div class="kb-summary">
Terraform operational procedures — standard apply workflow, plan and apply strategies, change readiness, workspace management, state operations, incident triage, and provider credential rotation.

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*
</div>

## Before you begin

- **Access:** Provider credentials configured (env vars or credential files; `terraform login` only stores an HCP Terraform / Terraform Enterprise API token)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Standard Apply Workflow

```d2
direction: down

w: "Edit the code" {shape: rectangle}
f: "terraform fmt\nterraform validate" {shape: rectangle}
p: "terraform plan\n-out=tfplan" {shape: rectangle}
q: "Is the plan\napproved?" {shape: diamond}
a: "terraform apply tfplan" {shape: rectangle}
z: "Does a new plan show\nno changes?" {shape: diamond}
ok: "Done" {shape: rectangle}
x: "Find out why\nbefore going on" {shape: rectangle}

w -> f
f -> p
p -> q: "review"
q -> w: "No"
q -> a: "Yes"
a -> z
z -> ok: "Yes"
z -> x: "No"
```

Use `-target` sparingly — it creates drift between the plan and real state if overused.

### Passing Variables at Apply Time

```bash
# Inline variable values
terraform apply -var="instance_type=t3.medium" -var="region=eu-west-1"

# From a var file
terraform apply -var-file="envs/production.tfvars"

# From environment variables (TF_VAR_ prefix)
export TF_VAR_db_password="s3cretpassword"
terraform apply
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/apply
Values given with -var, -var-file or TF_VAR_ are not prompted for; Terraform shows the plan and asks "Do you want to perform these actions?" (only "yes" is accepted) before applying.
```

### Apply in CI/CD Pipelines

```yaml
# GitHub Actions example
- name: Terraform Init
  run: terraform init
  working-directory: infra/

- name: Terraform Plan
  id: plan
  run: terraform plan -out=tfplan -no-color
  working-directory: infra/
  env:
    AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
    AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}

- name: Terraform Apply
  if: github.ref == 'refs/heads/main'
  run: terraform apply -auto-approve tfplan
  working-directory: infra/
```

### Apply Behaviour Reference

| Flag | Effect |
|---|---|
| `-auto-approve` | Skip interactive confirmation |
| `-target=resource` | Limit apply to specific resource(s) |
| `-var="key=val"` | Pass a variable inline |
| `-var-file=file.tfvars` | Load variables from a file |
| `-parallelism=N` | Concurrent resource operations (default 10) |
| `-refresh=false` | Skip state refresh (faster, less safe) |
| `-compact-warnings` | Summarise warnings instead of full detail |

---

## Plan Workflows

### terraform plan Basics

`terraform plan` generates an execution plan showing what changes Terraform will make.

```bash
# Basic plan — shows changes, does not apply
terraform plan

# Plan with variable file
terraform plan -var-file="envs/prod.tfvars"

# Plan with inline variable
terraform plan -var="instance_count=3"

# Plan with exit codes (useful in scripts)
terraform plan -detailed-exitcode
# 0 = no changes, 1 = error, 2 = changes pending
```

### Saving Plan Files

Saving a plan guarantees the apply step executes exactly what was reviewed.

```bash
# Save plan to a binary file
terraform plan -out=tfplan

# View a saved plan in human-readable form
terraform show tfplan

# View as JSON for scripting / audit
terraform show -json tfplan > plan.json

# Extract resource changes from JSON plan
terraform show -json tfplan | \
  jq '.resource_changes[] | {address, actions: .change.actions}'

# Apply from a saved plan (no confirmation prompt)
terraform apply tfplan
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/show
terraform show tfplan prints the saved plan; terraform show -json tfplan prints the JSON plan (resource_changes[].change.actions); terraform apply tfplan applies without a confirmation prompt.
```

### Reading Plan Output

Understanding the plan output symbols:

| Symbol | Meaning |
|---|---|
| `+` green | Resource will be created |
| `-` red | Resource will be destroyed |
| `~` yellow | Resource will be updated in-place |
| `-/+` | Resource must be destroyed and recreated |
| `<=` | Data source will be read |

```text
# Example plan output snippet (not a command)
  # aws_instance.web will be updated in-place
  ~ resource "aws_instance" "web" {
        id            = "i-0abc12345def"
      ~ instance_type = "t3.small" -> "t3.medium"
        # (all other attributes unchanged)
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

### Plan Review Checklist

Before approving and applying a plan, verify:

- No unexpected destroys (`-` or `-/+` on production resources)
- Resource counts match expectations
- No sensitive variable values exposed in plain text
- `instance_type`, `ami`, `cidr_block` changes are intentional
- Dependencies between resources are reflected correctly
- Module outputs used by other resources are still valid

```bash
# Highlight destroy operations in a saved JSON plan
terraform show -json tfplan | \
  jq '.resource_changes[] | select(.change.actions[] == "delete") | .address'
```

### Plan in CI/CD

```yaml
# GitHub Actions — post plan output to PR comment
- name: Terraform Plan
  id: plan
  run: terraform plan -no-color -out=tfplan 2>&1 | tee plan_output.txt
  working-directory: infra/
  continue-on-error: true

- name: Post Plan to PR
  uses: actions/github-script@v7
  with:
    script: |
      const fs = require('fs');
      const plan = fs.readFileSync('infra/plan_output.txt', 'utf8');
      const output = `#### Terraform Plan\n\`\`\`\n${plan.slice(0, 60000)}\n\`\`\``;
      github.rest.issues.createComment({
        issue_number: context.issue.number,
        owner: context.repo.owner,
        repo: context.repo.repo,
        body: output
      });
```

### Useful Plan Flags

```bash
# Limit plan to specific resources
terraform plan -target=module.database

# Skip refreshing state (faster, use when you know state is current)
terraform plan -refresh=false

# Show only the plan, no preceding status messages
terraform plan -no-color 2>&1 | grep -E '^\s*(#|\+|~|-|Plan)'

# Generate a graph of the plan
terraform graph | dot -Tsvg > plan.svg
```

---

## Change Readiness

- [ ] `terraform plan` output reviewed and all proposed changes are intentional and approved
- [ ] State is not currently locked by another operation
- [ ] Correct workspace is selected for the target environment
- [ ] Sensitive variables (Vault/SSM/env) are accessible and not expired
- [ ] Remote backend is accessible and state file is current
- [ ] State file snapshot or manual backup taken before destructive operations
- [ ] Rollback plan documented (previous state file version identified in backend)
- [ ] CI pipeline passing on the branch to be applied

| Item | Status | Notes |
|---|---|---|
| `terraform plan` reviewed | | Approver name |
| State not locked | | Confirmed / Lock ID if present |
| Correct workspace | | Workspace name |
| State backup | | Backend version ID or manual copy |
| Rollback plan | | Previous state version reference |

---

## Maintenance Window

1. Notify team of the planned Terraform change and scope (workspace, resources affected).
2. Back up the state file — record the current backend version ID or copy state locally.
3. Confirm the state is not locked before starting.
4. Run `terraform plan -out=tfplan` and review the output one final time.
5. Execute `terraform apply tfplan`; monitor output for errors.
6. For destructive operations (`terraform state rm`, `terraform destroy`), pause after each resource and validate.
7. Use `terraform import` for any resources created out-of-band that must be brought under management.
8. Run `terraform plan` after apply to confirm zero changes remain.

---

## Post-Change Validation

- [ ] `terraform plan` shows zero changes after apply — state is consistent with infrastructure
- [ ] Resources are accessible and healthy in the provider console (AWS/Azure/GCP)
- [ ] State is not locked
- [ ] CI pipeline is passing on the applied branch
- [ ] Remote backend state file updated timestamp reflects the apply
- [ ] No deprecated resource warnings in `terraform validate` output
- [ ] Sensitive variable sources still accessible after the change
- [ ] Rollback state backup retained until the change is confirmed stable

---

## Incident Triage

- [ ] Check if state is locked — identify the lock holder and determine if it is stale
- [ ] Run `terraform plan` to detect drift between state and actual infrastructure
- [ ] Run `terraform show` to inspect the current recorded state for the affected resource
- [ ] Check provider API connectivity (AWS, Azure, GCP CLI auth working)
- [ ] Review recent `terraform apply` logs in CI for the last successful and failed runs
- [ ] If state is corrupt or inconsistent, restore from the last known-good state backup
- [ ] Use `terraform state list` and `terraform state show <resource>` to inspect specific resources

| Question | Answer |
|---|---|
| Is state locked? | `terraform force-unlock <lock-id>` if stale |
| Is there drift? | `terraform plan` output |
| Which resource is affected? | `terraform state show <resource>` |
| Is the provider API reachable? | Test with AWS/Azure/GCP CLI |
| Was a recent apply the cause? | Check CI apply logs |

## Import Existing Infrastructure

`terraform import aws_instance.example i-1234567890abcdef0` → verify state: `terraform state show aws_instance.example` → update HCL to match imported config.

```bash
# Write the resource block in your .tf file first (required before importing)
# resource "aws_instance" "example" {
#   # attributes will be populated from state after import
# }

# Import the resource into state
terraform import aws_instance.example i-1234567890abcdef0

# Verify the imported state
terraform state show aws_instance.example

# Alternative (Terraform 1.5+): declare an import block instead of running terraform import,
# then generate HCL for it (works only for resources named in import blocks)
terraform plan -generate-config-out=generated.tf

# Run plan — should show zero changes once HCL matches state
terraform plan
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/import and https://developer.hashicorp.com/terraform/language/import/generating-configuration
The final terraform plan prints "No changes. Your infrastructure matches the configuration." once the HCL matches the imported object.
```

```bash
# Common import address formats
terraform import aws_s3_bucket.logs my-bucket-name
terraform import azurerm_resource_group.rg /subscriptions/<sub>/resourceGroups/my-rg
terraform import google_compute_instance.vm projects/my-project/zones/us-east1-b/instances/my-vm
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/import
```

| Step | Action |
|---|---|
| 1 | Write the resource block in `.tf` (placeholder — attributes not needed yet) |
| 2 | Run `terraform import <address> <resource-id>` |
| 3 | Run `terraform state show <address>` to see what was imported |
| 4 | Update HCL attributes to match the imported state |
| 5 | Run `terraform plan` — expect zero changes when config matches state |

## Move State Between Workspaces

`terraform state mv -state-out=other.tfstate module.old module.new` (local backend only) or use `terraform workspace` commands → verify with `terraform plan` showing no changes.

```bash
# List existing workspaces
terraform workspace list

# Create a new workspace (new also switches to it)
terraform workspace new staging

# Move a resource address within the same state file
terraform state mv aws_instance.old_name aws_instance.new_name

# Move a resource to a different state file (legacy -state-out: local backend only)
terraform state mv \
  -state-out=staging.tfstate \
  module.app.aws_instance.web \
  module.app.aws_instance.web

# Pull state to a local file for manual editing
terraform state pull > current.tfstate

# Push a modified state file back to the remote backend
terraform state push current.tfstate

# Verify after any state move — expect zero changes
terraform plan
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/state/mv and https://developer.hashicorp.com/terraform/cli/commands/state/push
terraform workspace new prints: Created and switched to workspace "staging"! state push refuses a state with a different lineage or a lower serial than the destination unless -force is used.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | state push refused (differing lineage or higher remote serial) | `terraform state push` blocks a state whose lineage differs or whose serial is lower than the destination; pull the latest state first rather than using `-force` (https://developer.hashicorp.com/terraform/cli/commands/state/push). |

| Command | Purpose |
|---|---|
| `terraform workspace new <name>` | Create an isolated state environment |
| `terraform workspace select <name>` | Switch active workspace |
| `terraform state mv <src> <dst>` | Rename or refactor a resource address in state |
| `terraform state mv -state-out` | Move resource to a different state file (local backend only) |
| `terraform state pull / push` | Download or upload state from the remote backend |

## Manage Sensitive Outputs

Mark output as sensitive: set `sensitive = true` in the `output` block (see the example below; HCL allows only one argument in a single-line block) → access via: `terraform output -raw password` → never log sensitive outputs in CI.

```hcl
# outputs.tf
output "db_password" {
  description = "Database master password"
  value       = random_password.db.result
  sensitive   = true   # redacted in terraform apply/plan output
}

output "db_endpoint" {
  description = "Database connection endpoint"
  value       = aws_db_instance.main.endpoint
}
```

```bash
# Access a sensitive output value (prints raw value — handle with care)
terraform output -raw db_password

# Access as JSON — NOTE: -json and -raw print sensitive values in plain text
terraform output -json

# Pass a sensitive output to another tool without logging it
DB_PASS=$(terraform output -raw db_password)
PGPASSWORD="$DB_PASS" psql -h "$DB_HOST" -U admin -d mydb -c "\l"

# Never do this — exposes the value in CI logs
echo "Password is: $(terraform output -raw db_password)"
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/output
terraform output -raw and terraform output -json both print sensitive values in plain text; only the plain terraform output listing shows <sensitive>.
```

| Practice | Reason |
|---|---|
| `sensitive = true` on output | Redacts value in `plan` and `apply` console output |
| `terraform output -raw` | Retrieves the raw string value (unredacted, even if sensitive) for use in scripts |
| Store secrets in Vault/SSM | Do not rely on Terraform state as a secrets store |
| Encrypt remote backend | State contains sensitive output values in plain text |
| Never `echo` sensitive outputs | Avoids leaking values into CI logs or shell history |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Terraform — Health Checks](../health-checks/)
- [Terraform — CLI Reference](../cli-reference/)
- [Terraform — Common Issues](../../troubleshooting/common-issues/)
