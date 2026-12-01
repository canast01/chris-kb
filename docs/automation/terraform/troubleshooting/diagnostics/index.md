---
tags:
  - terraform
  - troubleshooting
search:
  boost: 1.5
description: "Terraform diagnostic commands: enable TF_LOG trace logging, inspect plan output as JSON, audit state with terraform state commands, debug provider..."
---
# Terraform — Diagnostics

<div class="kb-summary">
Terraform diagnostic commands: enable TF_LOG trace logging, inspect plan output as JSON, audit state with terraform state commands, debug provider authentication, diagnose backend connectivity, and safely recover from state lock incidents.

*Applies to: Terraform CLI 1.x (checked against 1.17.2) / OpenTofu 1.x*
</div>

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_validate_and_format: "Step 1 — Validate and format" {shape: rectangle}
step_2_enable_debug_logging: "Step 2 — Enable debug logging" {shape: rectangle}
step_3_debug_provider_authentication: "Step 3 — Debug provider authentication" {shape: rectangle}
step_4_inspect_and_audit_state: "Step 4 — Inspect and audit state" {shape: rectangle}
step_5_diagnose_backend_connectivity: "Step 5 — Diagnose backend connectivity" {shape: rectangle}
step_6_state_lock_recovery_caution: "Step 6 — State lock recovery (caution)" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_validate_and_format: investigate
symptom -> step_2_enable_debug_logging: investigate
symptom -> step_3_debug_provider_authentication: investigate
symptom -> step_4_inspect_and_audit_state: investigate
symptom -> step_5_diagnose_backend_connectivity: investigate
symptom -> step_6_state_lock_recovery_caution: investigate
step_1_validate_and_format -> resolution
step_2_enable_debug_logging -> resolution
step_3_debug_provider_authentication -> resolution
step_4_inspect_and_audit_state -> resolution
step_5_diagnose_backend_connectivity -> resolution
step_6_state_lock_recovery_caution -> resolution
```

## Before you begin

- **Access:** Provider credentials configured (env vars, credential file, or `terraform login`); read access to the backend (S3 bucket, Azure container, HCP Terraform workspace)
- **Gather first:** the exact error message from `terraform plan` or `terraform apply`, the provider name and version, and whether a state lock is present
- **Never edit `.tfstate` directly:** Terraform tracks `lineage` and `serial` and `state push` refuses mismatches (https://developer.hashicorp.com/terraform/cli/commands/state/push); manual edits can corrupt state and may require re-import
- **State backups:** `terraform state pull > backup-$(date +%F).tfstate` before any state manipulation command
- **force-unlock caution:** only use `terraform force-unlock` after confirming the process that set the lock is truly gone — removing an active lock allows concurrent applies, which corrupts state

---

## Step 1 — Validate and format

```bash
# Check configuration syntax without calling any provider APIs
terraform validate
# Expected: "Success! The configuration is valid."
# If error: the output includes file path and line number

# Check and fix formatting (catches common style issues that can cause parse errors)
terraform fmt -check -recursive
terraform fmt -recursive   # auto-fix formatting

# Verify provider versions in use
terraform version
# Shows: Terraform version + all provider plugins with versions

# List all providers declared and their source addresses
terraform providers
# Output: dependency tree of modules → providers
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/validate, https://developer.hashicorp.com/terraform/cli/commands/version and https://developer.hashicorp.com/terraform/cli/commands/providers
terraform validate prints "Success! The configuration is valid."; terraform version prints "Terraform v<version>", the platform and "+ provider <address> v<version>" lines.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid or unsupported block type on main.tf line 42, in resource "aws_instance" "web"` | Review the resource block syntax and ensure the resource type matches the provider schema. |
    | `Error: Unsupported argument on variables.tf line 15, in variable "instance_count"` | Remove or correct the argument name; check the Terraform documentation for valid variable block arguments. |
    | `Error: Failed to query available provider versions on registry.terraform.io` | Verify internet connectivity and that the provider registry is accessible, or configure a custom registry mirror. |
---

## Step 2 — Enable debug logging

```bash
# Enable trace-level logging (most verbose — includes all provider API calls)
export TF_LOG=TRACE
export TF_LOG_PATH=./terraform-debug-$(date +%F-%H%M).log
terraform plan 2>&1 | tee /tmp/tf-plan-output.txt

# Provider-only trace (reduces noise if only provider API calls are needed)
export TF_LOG_PROVIDER=DEBUG   # provider logs only; TF_LOG_CORE does the same for core
unset TF_LOG
terraform plan 2>&1 | tee /tmp/tf-plan-output.txt

# After diagnosis — unset to avoid trace log overhead
unset TF_LOG TF_LOG_PROVIDER TF_LOG_PATH

# Search the trace log for the root cause
grep -i "error\|fail\|denied\|unauthorized" terraform-debug-*.log | head -50

# Find provider API calls and their response codes
grep -E "HTTP.*[45][0-9][0-9]" terraform-debug-*.log | head -20
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/internals/debugging
Log lines carry a timestamp and a [TRACE]/[DEBUG]/[INFO]/[WARN]/[ERROR] level; the exact provider messages depend on the provider.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `AccessDenied: User: arn:aws:iam::123456789012:user/terraform is not authorized to perform: ec2:ModifyInstanceAttribute` | Add the required IAM policy action `ec2:ModifyInstanceAttribute` to the Terraform user's IAM role or policy. |
    | `HTTP 403 Forbidden` | Verify AWS credentials are correct and the IAM user/role has permissions for the resource being modified; check credential expiration with `aws sts get-caller-identity`. |
    | `HTTP 401 Unauthorized - Invalid AWS credentials` | Ensure AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY environment variables are set correctly or update your AWS credentials file at `~/.aws/credentials`. |
---

## Step 3 — Debug provider authentication


!!! danger "Commands that printed secrets removed"
    The old block **printed the values of login settings**. They could include AWS keys and session tokens, the Azure app's secret, the vSphere password or a Google key. It could also print part of a saved AWS login file, and the start of a Google token. Another command put the vSphere password in a web address. **Don't run the old commands again, or share their output.** If a secret may have been exposed, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. Deleting your copy doesn't make it safe again. This is general safety guidance. It wasn't checked against a vendor guide.

```bash
# Show which settings exist, without showing their values
for name in AWS_PROFILE AWS_REGION AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY \
            ARM_CLIENT_ID ARM_CLIENT_SECRET ARM_TENANT_ID ARM_SUBSCRIPTION_ID \
            GOOGLE_CREDENTIALS VSPHERE_SERVER VSPHERE_USER VSPHERE_PASSWORD; do
  if printenv "$name" > /dev/null; then
    echo "$name: set (value hidden)"
  else
    echo "$name: not set"
  fi
done
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

**"Set" doesn't prove that sign-in works, and the value may be blank.** It only checks these settings. Sign-in could also use a file, a profile, a cloud role or another setting. Follow each provider's guide, check that you're using the right account, and **never print secrets or login files**.

---

## Step 4 — Inspect and audit state

```bash
# Safe state inspection commands (read-only, no changes)

# List all resources tracked in state
terraform state list
# Each line: resource_type.resource_name (e.g., aws_instance.web01)

# Show all attributes for a specific resource
terraform state show aws_instance.web01
# Compare these values to what the cloud console shows
# Discrepancies = drift; review with terraform plan -refresh-only (terraform refresh is deprecated)

# Pull remote state as JSON for offline inspection
terraform state pull | jq '.' > /tmp/state-$(date +%F).json
# Count resources in state
terraform state pull | jq '.resources | length'
# Find a specific resource by attribute value
terraform state pull | jq '.resources[] | select(.type == "aws_s3_bucket") | {name, instances}'

# Check backend configuration
cat .terraform/terraform.tfstate          # last-known backend configuration
cat .terraform/environment                # name of the active workspace
# For S3 backend: also check DynamoDB for an active lock entry
aws dynamodb scan --table-name <lock-table-name> --filter-expression "attribute_exists(LockID)"
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/state/list, https://developer.hashicorp.com/terraform/cli/commands/state/show and https://developer.hashicorp.com/terraform/cli/commands/state/pull
With deprecated DynamoDB locking, a lock item has LockID = "<bucket>/<key>" and an Info attribute holding the lock details as JSON; a separate "<bucket>/<key>-md5" item holds the state Digest (https://github.com/hashicorp/terraform/blob/main/internal/backend/remote-state/s3/client.go).
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: error reading state: state file not found` | Ensure you are in the correct Terraform working directory and have initialized the backend with `terraform init`. |
    | `Error: error reading the S3 bucket in the current account: AccessDenied` | Verify your AWS credentials have `s3:GetObject` and `dynamodb:Scan` permissions for the state bucket and lock table. |
---

## Step 5 — Diagnose backend connectivity

```bash
# Re-initialize the backend (safe — does not change state)
terraform init -reconfigure
# If this fails, the backend endpoint is unreachable or credentials lack access

# For S3 backend — test directly
aws s3 ls s3://<state-bucket>/<state-prefix>/
# Expected: lists state file(s); if AccessDenied = IAM permission issue

# For Azure blob backend
az storage blob list \
  --account-name <storage-account> \
  --container-name <container> \
  --prefix <workspace-key> \
  --auth-mode login

# For HCP Terraform
curl -s -H "Authorization: Bearer $(cat ~/.terraform.d/credentials.tfrc.json | jq -r '.credentials."app.terraform.io".token')" \
  "https://app.terraform.io/api/v2/organizations" | jq '.data[].attributes.name'
# Expected: your organization name

# Diagnose state lock (S3 backend with deprecated DynamoDB locking)
# Check if a lock exists in DynamoDB (LockID = "<bucket>/<key>"; the "-md5" item is the state digest, not the lock)
aws dynamodb get-item \
  --table-name <dynamodb-lock-table> \
  --key '{"LockID": {"S": "<s3-bucket>/<state-prefix>/terraform.tfstate"}}' \
  --query 'Item'
# If output is non-empty, a lock is active; the lock ID for force-unlock is in the Info JSON
# With use_lockfile = true, check for the S3 object <key>.tflock instead:
aws s3 ls s3://<s3-bucket>/<state-prefix>/terraform.tfstate.tflock
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/init and https://developer.hashicorp.com/terraform/language/backend/s3
A DynamoDB lock item contains only LockID and Info (lock details as JSON) (https://github.com/hashicorp/terraform/blob/main/internal/backend/remote-state/s3/client.go).
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (AccessDenied) when calling the ListBucket operation: Access Denied` | Verify the IAM role/user has `s3:ListBucket` and `s3:GetObject` permissions on the state bucket. |
    | `error: Item not found` | No lock exists; if Terraform is hanging, check for network connectivity to DynamoDB or verify the lock table name matches your backend configuration. |
---

## Step 6 — State lock recovery (caution)

```bash
# SAFE: Back up state before any lock operation
terraform state pull > /tmp/state-backup-$(date +%F-%H%M).tfstate

# Check the lock info (Terraform includes lock ID in the error message)
# Error looks like: "Error: Error locking state: Error acquiring the state lock"
# Note the Lock ID from the error message

# Verify the locking process is truly gone before unlocking
# For CI/CD runners: check if the pipeline run that acquired the lock has terminated
# For local workstations: check if another terminal session is running terraform

# Unlock only when you are certain no other process holds the lock
terraform force-unlock <lock-id>
# This is irreversible; if a legitimate apply was in progress, it will continue writing to
# a state that is now also unlocked — resulting in corrupted state

# After force-unlock: immediately run plan to verify state consistency
terraform plan
```


```text title="Expected output"
state-backup-2024-01-15-143022.tfstate
(no output — command completes silently)

Acquiring state lock. This may take a few moments...
Acquiring state lock. This may take a few moments...

Terraform will perform the following actions:

  # aws_instance.web will be updated in-place
  ~ resource "aws_instance" "web" {
      ~ tags = {
          ~ "Environment" = "staging" -> "production"
        }
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Error locking state: Error acquiring the state lock: ConditionalCheckFailedException: The conditional request failed` | Run `terraform force-unlock <lock-id>` only after confirming no active terraform process holds the lock by checking CI/CD pipeline status or other terminal sessions. |
    | `Error: error reading state: failed to read state from backend: AccessDenied: User is not authorized to perform: dynamodb:GetItem` | Verify your AWS credentials have DynamoDB read/write permissions for the state lock table (typically `terraform-locks`). |
---

## Plan inspection

```bash
# Save a plan in binary format, then inspect
terraform plan -out=tfplan
terraform show tfplan                 # Human-readable

# Machine-readable JSON plan
terraform show -json tfplan | jq '.' > /tmp/plan.json

# Find all resources that will change
terraform show -json tfplan | jq '.resource_changes[] | select(.change.actions[] != "no-op") | {address, actions: .change.actions}'

# Find resources that will be destroyed
terraform show -json tfplan | jq '.resource_changes[] | select(.change.actions[] == "delete") | .address'

# Visualise resource dependency graph
terraform graph | dot -Tsvg > /tmp/tf-graph.svg
# Open in a browser or SVG viewer to trace dependency cycles
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/show and https://developer.hashicorp.com/terraform/cli/commands/graph
terraform show tfplan prints the saved plan; the jq filters print resource addresses and actions from resource_changes; terraform graph prints DOT text.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: No configuration files found in working directory.` | Run `terraform init` first to initialize the working directory and download required providers. |
    | `jq: parse error: Invalid JSON text at line 1` | Ensure the plan file exists and is valid by running `terraform plan -out=tfplan` before attempting to parse it with `jq`. |
    | `Error: Graphviz not found in PATH` | Install Graphviz with `apt-get install graphviz` (Ubuntu/Debian) or `brew install graphviz` (macOS) to convert the graph to SVG format. |
---

## See also

- [Terraform — Common Issues](../common-issues/)
- [Terraform — Escalation](../escalation/)
- [Terraform — Health Checks](../../operations/health-checks/)

## Verify resolution

- `terraform validate` returns `"The configuration is valid."`
- `terraform plan` shows the expected set of changes (or `No changes.`) with no errors
- `terraform state list` matches the expected set of managed resources
- For backend issues: `terraform init` completes without error and state is accessible
- After any state manipulation: run `terraform plan` and confirm no unexpected changes appear
