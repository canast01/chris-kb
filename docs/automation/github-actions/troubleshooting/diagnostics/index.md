---
tags:
  - github-actions
  - troubleshooting
search:
  boost: 1.5
description: "GitHub Actions diagnostic commands: enable step-level debug logging, inspect run logs with gh CLI, diagnose self-hosted runner failures, debug OIDC and..."
---
# GitHub Actions — Diagnostics

<div class="kb-summary">
GitHub Actions diagnostic commands: enable step-level debug logging, inspect run logs with gh CLI, diagnose self-hosted runner failures, debug OIDC and secret injection issues, and collect runner _diag/ logs for GitHub support cases.

*Applies to: GitHub Actions (Cloud and self-hosted runners)*
</div>

```d2
direction: right

A: "Workflow Failure" {shape: rectangle}
B: "gh run view RUN_ID\nFind failing step" {shape: rectangle}
C: "C" {shape: rectangle}
D: "Enable debug secrets\nACTIONS_STEP_DEBUG=true" {shape: rectangle}
E: "Re-run failed jobs\nwith debug enabled" {shape: rectangle}
F: "F" {shape: rectangle}
G: "Check runner status\nSettings → Actions → Runners" {shape: rectangle}
H: "Add diagnostic step\nPrint caller identity" {shape: rectangle}
I: "Check secret scope\nrepo vs env vs org" {shape: rectangle}
J: "Self-hosted: test network\ncurl https://github.com" {shape: rectangle}
K: "Read _diag/ logs\non runner host" {shape: rectangle}
L: "Check workflow\npermissions: id-token: write" {shape: rectangle}
M: "gh secret list\nVerify secret exists" {shape: rectangle}
N: "Open GitHub SR\nsupport.github.com" {shape: rectangle}

A -> B
C -> D
D -> E
F -> G
F -> H
F -> I
F -> J
G -> K
H -> L
I -> M
K -> N
E -> N
L -> N
M -> N
J -> N
```

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_inspect_run_logs_with_gh_cli: "Step 1 — Inspect run logs with gh CLI" {shape: rectangle}
step_2_enable_debug_logging: "Step 2 — Enable debug logging" {shape: rectangle}
step_3_diagnose_oidc_and_authenticat: "Step 3 — Diagnose OIDC and authentication issues" {shape: rectangle}
step_4_check_secrets_and_variables: "Step 4 — Check secrets and variables" {shape: rectangle}
step_5_diagnose_selfhosted_runner_is: "Step 5 — Diagnose self-hosted runner issues" {shape: rectangle}
log_locations: "Log locations" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_inspect_run_logs_with_gh_cli: investigate
symptom -> step_2_enable_debug_logging: investigate
symptom -> step_3_diagnose_oidc_and_authenticat: investigate
symptom -> step_4_check_secrets_and_variables: investigate
symptom -> step_5_diagnose_selfhosted_runner_is: investigate
symptom -> log_locations: investigate
step_1_inspect_run_logs_with_gh_cli -> resolution
step_2_enable_debug_logging -> resolution
step_3_diagnose_oidc_and_authenticat -> resolution
step_4_check_secrets_and_variables -> resolution
step_5_diagnose_selfhosted_runner_is -> resolution
log_locations -> resolution
```

## Before you begin

- **Access:** Repository admin or Actions write access; `gh` CLI authenticated (`gh auth login`)
- **Gather first:** the run ID (shown in the Actions UI URL), the failing step name, and the exact error text from the step log
- **Scope:** confirm whether the failure is in a specific step, a specific job, only on self-hosted runners, or all workflows in the repository
- **Secrets caution:** debug secrets (`ACTIONS_STEP_DEBUG`, `ACTIONS_RUNNER_DEBUG`) cause verbose output that may include environment variable values — never set these in public repositories

---

## Step 1 — Inspect run logs with gh CLI

```bash
# List recent workflow runs for a repository
gh run list --repo <owner>/<repo> --limit 20
# Output columns: STATUS, TITLE, WORKFLOW, BRANCH, EVENT, ID, ELAPSED, AGE

# View a specific run summary
gh run view <run-id>
# Shows: job list, each job's status, timing

# View detailed logs for a run (all jobs)
gh run view <run-id> --log
# Streams the complete log; useful for piping through grep

# View only failing steps (faster for long runs)
gh run view <run-id> --log-failed

# Download the full log archive as a ZIP (gh run download fetches artifacts, not logs)
gh api repos/{owner}/{repo}/actions/runs/<run-id>/logs > run-logs-<run-id>.zip

# Watch a currently-running workflow in real time
gh run watch <run-id>

# Search logs for a specific error pattern
gh run view <run-id> --log | grep -i "error\|failed\|exit code"
```


```text title="Expected output"
Output varies; see https://cli.github.com/manual/gh_run_list and https://cli.github.com/manual/gh_run_view
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: authentication required` | Run `gh auth login` to authenticate with GitHub CLI before running workflow commands. |
    | `Error: HTTP 404: Not Found` | Verify the repository owner/name is correct and you have access; check with `gh repo view <owner>/<repo>`. |
    | `Error: run not found` | Confirm the run ID exists by listing recent runs with `gh run list --repo <owner>/<repo>` first. |
---

## Step 2 — Enable debug logging

Debug logging is activated by setting a secret **or a variable** named `ACTIONS_STEP_DEBUG` / `ACTIONS_RUNNER_DEBUG` to `true`; if both are set, the secret takes precedence (https://docs.github.com/en/actions/how-tos/monitor-workflows/enable-debug-logging).

```text
To enable in GitHub UI:
  1. Navigate to: Repository → Settings → Secrets and variables → Actions
  2. Click "New repository secret" (or use the Variables tab)
  3. Add: Name = ACTIONS_STEP_DEBUG, Value = true
  4. Add: Name = ACTIONS_RUNNER_DEBUG, Value = true
  5. Re-run the failing jobs: Actions → select the run → Re-run failed jobs

ACTIONS_STEP_DEBUG = true  → more debug events in the step logs
ACTIONS_RUNNER_DEBUG = true → adds the runner and worker process logs (runner-diagnostic-logs folder in the log archive)

Remove these secrets/variables when done — they increase log volume.
```

To dump all environment variables in a workflow step (useful for diagnosing secret injection and context issues):

```yaml
- name: Dump environment
  run: env | sort
  # WARNING: this will print all env vars including injected secrets as masked values
  # Secrets show as *** but their PRESENCE is confirmed

- name: Dump GitHub context
  run: echo '${{ toJSON(github) }}'

- name: Dump runner context
  run: echo '${{ toJSON(runner) }}'
```

---

## Step 3 — Diagnose OIDC and authentication issues

GitHub Actions can obtain short-lived cloud tokens via OIDC. If OIDC fails, verify the workflow permissions and the cloud trust policy.

```yaml
# Required permission block for OIDC token issuance
permissions:
  id-token: write
  contents: read
```

```yaml
# Add a diagnostic step in the workflow to verify identity after OIDC
# For AWS:
- name: Verify OIDC identity
  run: aws sts get-caller-identity
  # Expected JSON: { "UserId": "...", "Account": "123456789012", "Arn": "arn:aws:sts::..." }
  # If fails: "An error occurred (AccessDenied)" → OIDC trust policy is not matching the token claims

# For Azure:
- name: Verify Azure identity
  run: az account show
  # Expected: subscription details showing the service principal

# GitHub OIDC token claims that the cloud trust policy must match:
#   iss:  https://token.actions.githubusercontent.com
#   sub:  repo:<owner>/<repo>:ref:refs/heads/<branch>   (or :environment:<name>)
#   aud:  sts.amazonaws.com (AWS) or api://AzureADTokenExchange (Azure)
```


```text title="Expected output"
{
    "UserId": "AIDACKCEVSQ6C2EXAMPLE",
    "Account": "123456789012",
    "Arn": "arn:aws:sts::123456789012:assumed-role/github-actions-role/github-actions-session"
}
{
    "cloudName": "AzureCloud",
    "homeTenantId": "12345678-1234-1234-1234-123456789012",
    "id": "87654321-4321-4321-4321-210987654321",
    "isDefault": true,
    "name": "Production-Subscription",
    "state": "Enabled",
    "tenantId": "12345678-1234-1234-1234-123456789012",
    "user": {
        "name": "github-actions@example.onmicrosoft.com",
        "type": "servicePrincipal"
    }
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: The subscription of account 'example@contoso.com' has been disabled.` | Verify the Azure subscription is active and the service principal has the correct role assignment in that subscription. |
    | `InvalidParameterValue: Invalid OIDC request provided to STS AssumeRoleWithWebIdentity` | Ensure the OIDC trust policy's `Subject` claim matches the exact GitHub token `sub` value (e.g., `repo:owner/repo:ref:refs/heads/main`), including branch or environment name. |
**If OIDC fails with "AccessDenied" or "InvalidIdentityToken":**
1. Verify the workflow has `permissions: id-token: write`
2. Check the cloud trust policy `Condition` block — the `sub` claim must match the exact branch or environment
3. For GitHub Enterprise: verify the OIDC provider URL matches your GHE instance hostname

---

## Step 4 — Check secrets and variables

```bash
# List all secrets defined in a repository (names only; values are never shown)
gh secret list --repo <owner>/<repo>

# List secrets for a specific environment
gh secret list --repo <owner>/<repo> --env <environment-name>

# List organization-level secrets
gh secret list --org <org-name>

# Set a secret from CLI (e.g., to update a rotated credential)
gh secret set MY_SECRET --repo <owner>/<repo> < /path/to/secret-value.txt
```


```text title="Expected output"
gh secret list columns: NAME, UPDATED (org adds VISIBILITY); gh secret set prints: ✓ Set Actions secret MY_SECRET for <owner>/<repo>
See https://cli.github.com/manual/gh_secret_list and https://cli.github.com/manual/gh_secret_set
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: HTTP 404: Not Found (https://api.github.com/repos/owner/repo/actions/secrets)` | Verify the repository name is correct and you have push access to the repository. |
    | `Error: authentication required` | Ensure you are authenticated with `gh auth login` and have the appropriate token scopes (repo or org). |
    | `Error: HTTP 422: Validation Failed` | Check that the secret name contains only alphanumeric characters and underscores, and does not start with a number. |
**Secret scope troubleshooting:**
- If a secret is set at org level, confirm the org secret's repository access policy includes this repository; if the same name exists at several levels, the environment secret overrides the repository secret, which overrides the organization secret (https://docs.github.com/en/actions/reference/security/secrets)
- If the secret is `***` in the log but the step still fails auth, the secret value itself may be wrong — re-set it
- If `${{ secrets.MY_SECRET }}` evaluates to an empty string, the secret name is likely misspelled or the wrong scope (repo vs env)

---

## Step 5 — Diagnose self-hosted runner issues

```bash
# Check runner registration status in GitHub
# Repository → Settings → Actions → Runners
# Status: Idle (healthy), Offline (not connected), Active (running a job)

# On the self-hosted runner host:
cd /path/to/actions-runner

# Check runner service status (if configured as a service)
# On Linux (systemd):
cat .service                      # prints the exact unit name
sudo systemctl status actions.runner.<org>-<repo>.<runnerName>.service
sudo journalctl -u actions.runner.<org>-<repo>.<runnerName>.service -n 100 --no-pager

# On Windows:
Get-Service -DisplayName "GitHub Actions Runner*" | Select-Object Name, Status

# Read runner diagnostic logs
ls _diag/
# Runner_<UTC timestamp>.log: new file each time the runner application starts
# Worker_<UTC timestamp>.log: one detailed log per job processed

tail -200 _diag/Runner_*.log | grep -i "error\|warn\|fail"
tail -200 _diag/Worker_*.log | grep -i "error\|warn\|fail"

# Test network from runner host
curl -v https://github.com            # Must succeed (443)
curl -v https://api.github.com        # GitHub API endpoint
nslookup github.com                   # DNS must resolve
./config.sh --check --url https://github.com/<org>/<repo> --pat <PAT>   # PASS/FAIL per GitHub service
```


```text title="Expected output"
Output varies; see https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/monitor-and-troubleshoot
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `sudo: systemctl: command not found` | Verify the runner is on a systemd-based Linux system; on older systems or non-Linux hosts, use the appropriate service manager (e.g., `launchctl` on macOS, `Get-Service` on Windows). |
    | `curl: (7) Failed to connect to github.com port 443: Connection refused` | Check that outbound HTTPS traffic is allowed on port 443 and no firewall/proxy is blocking access to GitHub's IP ranges. |
    | `ls: cannot access '_diag/': No such file or directory` | Ensure you are in the correct runner installation directory (`/path/to/actions-runner`) where the `_diag` folder is created after the runner starts. |
**Common self-hosted runner problems:**
- `Runner is offline` → runner service crashed or host rebooted without auto-start; check systemd service
- `No runners matching labels` → job `runs-on` label doesn't match any registered runner; check label assignments
- `Workflow is pending` → all matching runners are busy; check runner concurrency limits
- Registration token expired (tokens expire; see `expires_at` in the API response) → create a new one and re-register: `./config.sh --url <url> --token <new-token>`

---

## Log locations

| Component | Path / Location | What to look for |
|---|---|---|
| Run logs | GitHub UI → Actions → select run → download logs | Step-level output and timing |
| Runner diagnostics | `<runner-dir>/_diag/Runner_*.log` | Registration errors, job pickup failures |
| Job execution | `<runner-dir>/_diag/Worker_*.log` | Per-job execution trace |
| Runner service | `journalctl -u actions.runner.*.service` (Linux) | Service start/stop/crash events |
| GitHub audit log | Organization → Settings → Audit log | Workflow permission changes, secret access |

---

## See also

- [GitHub Actions — Common Issues](../common-issues/)
- [GitHub Actions — Escalation](../escalation/)
- [GitHub Actions — Health Checks](../../operations/health-checks/)

## Verify resolution

- The failing workflow run completes with a green checkmark on the same branch
- `gh run view <run-id>` shows all jobs as `completed` with `conclusion: success`
- If debug secrets were added, remove `ACTIONS_STEP_DEBUG` and `ACTIONS_RUNNER_DEBUG` after resolution
- For self-hosted runners: `systemctl status actions.runner.*` shows `active (running)` with no recent restarts
- Run the workflow 2–3 more times to confirm the fix is stable
