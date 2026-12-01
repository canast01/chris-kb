---
tags:
  - operations
  - terraform
description: "Terraform is HashiCorp's infrastructure-as-code tool. You describe your desired infrastructure in .tf files, and Terraform figures out what to create..."
---
# Terraform CLI Reference

<div class="kb-summary">
Terraform is HashiCorp's infrastructure-as-code tool. You describe your desired infrastructure in `.tf` files, and Terraform figures out what to create, change, or delete to reach that state.

*Applies to: Terraform CLI 1.x (checked against 1.17.2, released 2026-11-11)*
</div>

 State is stored in a `.tfstate` file — it's Terraform's record of what it has actually deployed.

> Install with `brew tap hashicorp/tap && brew install hashicorp/tap/terraform` (macOS), `apt install terraform` after adding the HashiCorp apt repository (Debian/Ubuntu), or download from https://developer.hashicorp.com/terraform/install. Run `terraform init` in any new working directory before other commands.

## Before you begin

- **Access:** Provider credentials configured (env vars or credential files); `terraform login` only stores an HCP Terraform / Terraform Enterprise API token
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## State Backend Topology

![State Backend Topology](../../../../assets/automation-terraform-operations-cli-reference-mermaid-svg.svg)

---

## Validate, Format & Providers

Check syntax, auto-format code, and inspect provider dependencies. Run `validate` and `fmt -check` in CI before planning.

```bash
# Validate configuration syntax
terraform validate

# Auto-format code to canonical style
terraform fmt
terraform fmt -recursive            # format all subdirectories
terraform fmt -check                # exit non-zero if any files need formatting (CI use)
terraform fmt -diff -write=false    # show what would change without writing

# Provider management
terraform providers                 # list required providers and their versions
terraform providers lock            # lock provider versions in .terraform.lock.hcl
terraform get                       # download modules referenced in configuration
terraform get -update               # update modules to latest allowed version

# Dependency graph (requires graphviz)
terraform graph | dot -Tsvg > graph.svg
terraform graph -type=plan | dot -Tpng > plan.png
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/validate, https://developer.hashicorp.com/terraform/cli/commands/fmt and https://developer.hashicorp.com/terraform/cli/commands/providers
terraform validate prints "Success! The configuration is valid."; terraform fmt lists the files it rewrote; terraform graph prints DOT (digraph) text.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid or unsupported characters in filename` | Remove special characters from .tf file names; Terraform only accepts alphanumeric, hyphens, and underscores. |
    | `Error: Module not found` | Verify the module source path in your configuration and run `terraform get` to download missing modules before validating. |
    | `Error: dot: command not found` | Install graphviz with `apt-get install graphviz` (Ubuntu/Debian) or `brew install graphviz` (macOS) before piping terraform graph output to dot. |
---

## State & Output

State is Terraform's source of truth about what's deployed. Use `state` commands carefully — modifying state incorrectly can cause Terraform to recreate resources or lose track of existing ones.

```bash
# List all resources tracked in state
terraform state list
terraform state list module.name    # resources in a specific module

# Show a resource's current state
terraform state show resource_type.name
terraform state show 'resource_type.name["key"]'

# Move a resource (rename without destroying)
terraform state mv resource_type.old resource_type.new

# Remove a resource from state (without deleting the real resource)
terraform state rm resource_type.name

# Backup and restore state
terraform state pull > backup.tfstate
terraform state push backup.tfstate

# Release a stuck state lock
terraform force-unlock <lock_id>

# Import an existing resource into Terraform management
terraform import resource_type.name <resource_id>
terraform import -var-file=prod.tfvars resource_type.name <id>

# Generate config for resources named in import blocks (Terraform 1.5+, experimental)
terraform plan -generate-config-out=generated.tf

# Outputs
terraform output
terraform output <output_name>
terraform output -json
terraform output -raw <output_name>   # plain string without quotes
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/state/list, https://developer.hashicorp.com/terraform/cli/commands/import and https://developer.hashicorp.com/terraform/cli/commands/output
terraform force-unlock asks "Do you really want to force-unlock?" unless -force is given (https://github.com/hashicorp/terraform/blob/main/internal/command/unlock.go).
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: resource resource_type.name not found in state` | Verify the resource exists in state with `terraform state list` and use the exact name including module paths. |
    | `Error: Error acquiring the state lock: ConflictException: Resource of type 'LockID' with identifier '<lock_id>' does not exist` | Confirm the lock ID is correct by checking the error message in your logs or cloud provider console before attempting force-unlock. |
    | `Error: resource_type.name: resource already exists in state` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |
---

## Workspaces

Workspaces let you manage multiple independent deployments (e.g., dev, staging, prod) from the same configuration with separate state files. Not available with all backends.

```bash
# List workspaces
terraform workspace list

# Create and switch
terraform workspace new <name>
terraform workspace select <name>

# Show current workspace
terraform workspace show

# Delete (must switch away first)
terraform workspace delete <name>
```


```text title="Expected output"
* default
  staging
  production

Created and switched to workspace "<name>"!
Switched to workspace "<name>".

staging

Deleted workspace "<name>".
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: workspace "production" does not exist` | Verify the workspace name with `terraform workspace list` before selecting. |
    | `Workspace "<name>" is your active workspace.` / `You cannot delete the currently active workspace.` | Switch to a different workspace with `terraform workspace select <other-name>` before deleting. |
---

## Console, Debug & Patterns

The interactive console evaluates expressions against your current state. Debug logging helps trace provider API calls when something isn't working.

```bash
# Interactive console (evaluate expressions against current state)
terraform console
# > module.name.output_value
# > var.my_var
# > length(var.list)

# Debug logging
TF_LOG=DEBUG terraform plan
TF_LOG=TRACE terraform apply
TF_LOG=DEBUG TF_LOG_PATH=./debug.log terraform plan   # TF_LOG_PATH needs TF_LOG set

# Common workflow patterns
# Full cycle (plan → save → apply saved plan)
terraform init && terraform plan -out=tfplan && terraform apply tfplan

# Refresh-only (sync state with reality without changing resources)
terraform apply -refresh-only

# Import an existing resource then verify nothing would change
terraform import resource_type.name <id> && terraform plan

# CI/CD pattern (non-interactive)
terraform init -input=false
terraform plan -input=false -out=tfplan
terraform apply -input=false tfplan
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/console and https://developer.hashicorp.com/terraform/internals/debugging
TF_LOG writes timestamped log lines to stderr (or to TF_LOG_PATH); TF_LOG_PATH has no effect unless TF_LOG is also set.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: No configuration files` | Run `terraform init` first to initialize the working directory and download provider plugins. |
    | `Error: Failed to read state file: stat .terraform/terraform.tfstate: no such file or directory` | Ensure the backend is properly configured and initialized with `terraform init`, or check that the state file path is correct. |
    | `Error: resource_type.name: resource not found` | Verify the resource address syntax matches your configuration (e.g., `aws_instance.example`) and that the resource exists in your Terraform code before importing. |
---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Terraform — Procedures](../procedures/)
- [Terraform — Scripts](../scripts/)
- [Terraform — Health Checks](../health-checks/)
