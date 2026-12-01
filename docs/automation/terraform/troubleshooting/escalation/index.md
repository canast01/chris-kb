---
tags:
  - terraform
  - troubleshooting
search:
  boost: 1.5
description: "Terraform escalation: when to open a HashiCorp support case, how to file a provider bug on GitHub, how to collect state and log diagnostics, and the..."
---
# Terraform — Escalation

<div class="kb-summary">
Terraform escalation: when to open a HashiCorp support case, how to file a provider bug on GitHub, how to collect state and log diagnostics, and the escalation path for state corruption, provider panics, and HCP Terraform outages.

*Applies to: Terraform CLI 1.x (checked against 1.17.2) / HCP Terraform (formerly Terraform Cloud) / Terraform Enterprise*
</div>

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "On-Call Engineer" as ENG
participant "Escalation\nSystem" as SYS
participant "Vendor Support" as SUP

ENG -> SYS: Severity Levels
SYS --> ENG: Output
ENG -> SYS: Pre-Escalation Triage Checklist
SYS --> ENG: Output
ENG -> SYS: Step-by-Step Data Collection
SYS --> ENG: Output
ENG -> SUP: Escalate with diagnostic bundle
SUP --> ENG: Case / resolution path

@enduml
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Access:** Backend credentials (S3, Azure Blob, GCS) to read and optionally restore the state file; provider credentials
- **Gather first:** exact error message, `terraform version` output, provider name and version, and current workspace name
- **State backup:** before any recovery action, always take a manual backup of the state file first (`terraform state pull > backup-$(date +%F).tfstate`)
- **Scope:** confirm whether the issue is a provider API error (external), a Terraform core bug, or a state consistency problem
- **Do not retry blind:** do not run `terraform apply` again if the previous apply left infrastructure in an unknown partial state — assess with `terraform plan` first

---

## Severity Levels

| Severity | Definition | Support Channel |
|---|---|---|
| S1 — Critical | HCP Terraform / Terraform Enterprise platform down; state corruption with data loss risk; production infrastructure stuck | HashiCorp support: support.hashicorp.com + phone (Enterprise SLA) |
| S2 — High | Provider panic crashing all applies; state locked preventing all changes; Sentinel blocking critical deploys | HashiCorp support: support.hashicorp.com |
| S3 — Medium | Single resource in wrong state; provider returning intermittent errors; plan output incorrect | GitHub issue on relevant provider repo |
| S4 — Low | Feature request; configuration question; performance tuning | Community: discuss.hashicorp.com |

## Pre-Escalation Triage Checklist

| Check | Command | Expected |
|---|---|---|
| Terraform core version | `terraform version` | Expected version; no update notice for critical path |
| Provider version pinned | Check `.terraform.lock.hcl` | Provider hash present; version constraint satisfied |
| Backend accessible | `terraform init` with `-reconfigure` | No backend authentication error |
| State lock status | `terraform state list` or check backend lock table | No lock; or lock with identifiable owner |
| Plan can be generated | `terraform plan -input=false` | Plan output (even with errors) — not a panic |
| Provider credentials valid | `terraform providers` then test API call | No `auth` or `403` errors |
| State consistent with reality | `terraform plan` shows expected drift | No unexpected destroy actions or phantom resources |

---

## Step-by-Step Data Collection

### 1. Collect version and provider info

```bash
# Core version and all providers
terraform version 2>&1 | tee /tmp/tf-versions.txt

# Provider constraints and locked versions
cat .terraform.lock.hcl
cat versions.tf

# Current workspace
terraform workspace show

# All providers with their sources
terraform providers 2>&1
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/version and https://developer.hashicorp.com/terraform/cli/commands/providers
terraform version prints "Terraform v<version>", the platform and "+ provider <address> v<version>" lines; an out-of-date notice points to https://developer.hashicorp.com/terraform/install.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Failed to query available provider packages` | Run `terraform init` to download and cache the required providers before running diagnostics. |
    | `Error reading .terraform.lock.hcl: no such file or directory` | Execute `terraform init` in the working directory to generate the lock file and download providers. |
### 2. Collect debug-level logs

```bash
# Set trace logging — WARNING: trace logs can contain sensitive values; sanitise before sharing
export TF_LOG=TRACE
export TF_LOG_PATH=/tmp/terraform-trace-$(date +%F-%H%M%S).log

# Re-run the failing command (plan or apply)
terraform plan -input=false 2>&1 | tee /tmp/terraform-plan.log

# Unset after collection
unset TF_LOG TF_LOG_PATH
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/internals/debugging
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: open /tmp/terraform-trace-*.log: permission denied` | Verify `/tmp` is writable with `ls -ld /tmp` and check your user permissions. |
### 3. Collect state file safely

```bash
# Pull current state (always back up before recovery)
terraform state pull > /tmp/state-backup-$(date +%F-%H%M%S).tfstate

# Sanitise sensitive values before sharing with HashiCorp support
# DO NOT share raw state if it contains passwords, private keys, or tokens
# Instead, share the resource type/name structure:
terraform state list > /tmp/state-resource-list.txt
terraform show -json | python3 -c "
import sys, json
state = json.load(sys.stdin)
# Print only resource types and names, not attribute values
for res in state.get('values',{}).get('root_module',{}).get('resources',[]):
    print(f'{res[\"type\"]}.{res[\"name\"]}')
" > /tmp/state-structure.txt
```


```text title="Expected output"
state-backup-2024-01-15-143022.tfstate
aws_instance.web_server
aws_instance.db_replica
aws_rds_cluster.primary
aws_security_group.app_tier
aws_vpc.main
aws_subnet.private_a
aws_subnet.private_b
aws_iam_role.lambda_exec
aws_lambda_function.processor
aws_s3_bucket.artifacts
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `jq: command not found` | Install `jq` or use the Python JSON parser as shown; if using Python, ensure `python3` is in PATH. |
    | `Error reading state file: stat /tmp/state-backup-*.tfstate: no such file or directory` | Verify `/tmp` directory exists and has write permissions; check disk space with `df -h /tmp`. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Ensure `terraform show -json` runs successfully before piping to Python; run `terraform show -json` standalone to verify state is valid. |
### 4. Collect plan output in JSON format

```bash
# Save plan to a file
terraform plan -out=/tmp/tfplan -input=false 2>&1 | tee /tmp/plan-output.log

# Export plan in JSON format (contains full resource change details)
terraform show -json /tmp/tfplan > /tmp/tfplan.json

# Summarise: count of resources to add/change/destroy
python3 -c "
import json
with open('/tmp/tfplan.json') as f:
    plan = json.load(f)
changes = plan.get('resource_changes', [])
from collections import Counter
counts = Counter(c['change']['actions'][0] for c in changes if c.get('change',{}).get('actions'))
print(dict(counts))
"
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/plan and https://developer.hashicorp.com/terraform/cli/commands/show
The Python summary prints a dict of first actions, for example {'create': 1, 'update': 1, 'delete': 1}.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error reading plan file: stat /tmp/tfplan: no such file or directory` | Ensure `terraform plan -out=/tmp/tfplan` completes successfully before running `terraform show`; check disk space and write permissions on /tmp. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Verify the plan file is valid by running `terraform show -json /tmp/tfplan` manually; the plan may be corrupted or the file path incorrect. |
### 5. Write the timeline

```text
Terraform version: 1.9.3
Provider: hashicorp/aws v5.60.0 (or: hashicorp/vsphere v2.8.3)
Backend: S3 (bucket: tf-state-prod, key: production/terraform.tfstate, region: eu-west-1)
Workspace: production

Issue first observed: 2026-06-15 14:00 UTC
Last successful apply: 2026-06-15 11:30 UTC

Error observed (exact):
  Error: Provider produced inconsistent final plan
  → on main.tf line 45, in resource "aws_instance" "web":
  → 45: ami = var.ami_id
  → Provider produced inconsistent result after apply.

State status:
  Lock: None (or "Lock held by run-123456 since 14:05 UTC")
  Partial apply: Yes (3 of 7 resources created before failure)

Changes in 2h before issue:
  - Provider upgraded from aws v5.58.0 to v5.60.0 via automated lock update
  - No configuration changes

Blast radius:
  - 3 EC2 instances created but not fully configured (no security groups attached)
  - remaining 4 resources not created
  - No production traffic impact yet
```

---

## How to Open a HashiCorp Support Case

**For HCP Terraform (formerly Terraform Cloud) or Terraform Enterprise issues** (paid support):

1. Go to **support.hashicorp.com** and sign in with your HashiCorp Cloud Platform or Enterprise account.

2. Click **Submit a ticket**.

3. Under **Product**, select **HCP Terraform** or **Terraform Enterprise**.

4. Under **Severity**, select:
   - **1 — Critical**: HCP Terraform / Terraform Enterprise completely unavailable; state corruption; production infrastructure frozen
   - **2 — High**: Major feature blocked (all applies failing); Sentinel blocking critical pipeline
   - **3 — Medium**: Single workspace broken; non-critical feature unavailable
   - **4 — Low**: Feature request; usage question

5. In the **Subject**: `HCP Terraform — All applies failing with provider panic after aws provider upgrade to 5.60.0`.

6. In the **Description**, paste:
   - Terraform and provider versions
   - Backend type and workspace name
   - Timeline (from step 5)
   - Exact error message
   - Whether state is locked and with what run ID
   - Partial apply status

7. Upload attachments:
   - `tf-versions.txt`
   - `plan-output.log`
   - `terraform-trace-<date>.log` (sanitised — remove credential values)
   - `state-structure.txt` (resource names only, not values)

8. Click **Submit**. Case number arrives by email.

**For provider bugs** (open-source, no SLA):

1. Go to **github.com/hashicorp/terraform-provider-\<name\>/issues** and search first.
2. Click **New issue** → select **Bug report**.
3. Fill in the template: TF version, provider version, minimal reproduction config, expected vs actual behaviour.
4. Attach `terraform-trace-<date>.log` (remove credentials from the log before uploading).

---

## Escalation Path

```text
Step 1 — Identify the failure layer: Terraform Core, provider, backend, or HCP Terraform platform
         ↓
Step 2 — Provider bug: file GitHub issue on github.com/hashicorp/terraform-provider-<name>
         Include: minimal reproduction config, TF version, provider version, trace log
         ↓
Step 3 — State corruption: open HashiCorp support case at support.hashicorp.com
         Attach sanitised state structure, plan log, and timeline
         → Do NOT attempt manual state edit — wait for HashiCorp guidance
         ↓
Step 4 — HCP Terraform / Enterprise platform issue: open support case + check status.hashicorp.com
         For Enterprise: call the emergency contact number in your contract for S1
         ↓
Step 5 — If no progress in 4 hours for S1 / 1 business day for S2:
         → Add a case update: "Requesting escalation — [n] production environments frozen since [time]"
         ↓
Step 6 — For state corruption with data loss risk:
         → Restore from backend version history immediately (S3 versioning, GCS object versioning)
         → Document the restore in the SR before executing
```

---

## What NOT to Do

| Do NOT do this | Why | What to do instead |
|---|---|---|
| Edit the state file manually in a text editor | JSON is complex; a single mistake corrupts the entire state and Terraform cannot recover | Use `terraform state mv`, `terraform state rm`, or `terraform import` for state manipulation |
| Run `terraform force-unlock` without confirming the lock is stale | If the lock is held by an active run, force-unlock causes concurrent state writes | Confirm the locking run is dead (HCP Terraform: check runs page; S3: check the .tflock object or the deprecated DynamoDB lock table) |
| Run `terraform destroy -target` on partially applied resources to clean up | Destroy operations use the current (possibly corrupt) state — may destroy wrong resources | Take a manual backup first; use `terraform state rm` to disassociate only |
| Downgrade the provider version directly in `.terraform.lock.hcl` | Lock file hashes are cryptographic — manual edits will cause `init` to fail with hash mismatch | Use `terraform init -upgrade` with an explicit version constraint in `versions.tf` |
| Share the raw state file with external support | State files contain plaintext provider credentials, tokens, and private keys | Extract resource structure only (`terraform state list`); never attach the raw `.tfstate` file |

---

## State Recovery Reference

| Situation | Safe first step |
|---|---|
| State locked with no active run | `terraform force-unlock <lock-id>` — confirm run is dead first |
| Partial apply (some resources created) | `terraform plan` to assess actual drift; `terraform apply` to reconcile |
| State file corrupt | Restore from backend version history (S3 versioning); never edit state manually |
| Resource in wrong state | `terraform state rm <resource>` then `terraform import <resource> <id>` |
| Provider version regression | Restore previous `.terraform.lock.hcl`; run `terraform init` |
| Wrong workspace applied | `terraform workspace select <correct-workspace>` then `terraform plan` to verify |

---

## Useful Commands for Case Updates

```bash
# Snapshot current state for every case update
terraform version 2>&1
terraform workspace show
terraform state list 2>&1 | wc -l   # total resource count

# Check if lock is current (S3 backend with deprecated DynamoDB locking)
aws dynamodb get-item \
  --table-name <lock-table-name> \
  --key '{"LockID":{"S":"<bucket>/<key>"}}' \
  --region <region>

# Show what changed in the last successful apply (git diff on config)
git log --oneline -5
git diff HEAD~1 HEAD -- '*.tf'

# Verify backend accessibility
terraform init -reconfigure 2>&1 | tail -5

# List workspace states to confirm which workspace is affected
terraform workspace list
```


```text title="Expected output"
Output varies; see https://developer.hashicorp.com/terraform/cli/commands/init, https://developer.hashicorp.com/terraform/cli/commands/workspace/list and https://awscli.amazonaws.com/v2/documentation/api/latest/reference/dynamodb/get-item.html
A DynamoDB lock item contains LockID = "<bucket>/<key>" and an Info attribute holding the lock details as JSON (https://github.com/hashicorp/terraform/blob/main/internal/backend/remote-state/s3/client.go).
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Error acquiring the state lock` | Run `terraform force-unlock <LOCK_ID>` after verifying no other apply operations are running, then retry the command. |
    | `Error: error reading S3 Bucket in region <region>: AccessDenied: Access Denied` | Verify IAM permissions include `s3:GetObject` and `s3:ListBucket` on the state bucket, and check the AWS credentials being used. |
    | `fatal: your current branch 'main' does not have any commits yet` | Initialize the git repository with at least one commit before running git log commands. |
---

## See also

- [Terraform — Diagnostics](../diagnostics/)
- [Terraform — Common Issues](../common-issues/)

---

## Verify resolution

- Confirm `terraform plan` produces the expected diff with no panics or unexpected destroy actions
- Run `terraform apply` on a non-production environment first to confirm the fix is stable
- Verify the state file is consistent: `terraform show` should reflect actual infrastructure state
- Check the backend lock table — no stale lock entries remaining
- Monitor the next scheduled pipeline run to confirm automation is working end-to-end
